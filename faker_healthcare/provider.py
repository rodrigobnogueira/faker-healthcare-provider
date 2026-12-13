from calendar import monthrange
from collections import Counter
from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, cast

from faker.providers import BaseProvider, ElementsType

from .assessments import (
    ASSESSMENT_INSTRUMENTS,
    ASSESSMENT_SEVERITY_TIERS,
    CONDITION_ASSESSMENTS,
    PSYCHIATRIC_ICD10_CHAPTER,
    band_label_key,
)
from .clinical_labels import CLINICAL_LABELS, MEDICATION_NAMES
from .clinical_notes import (
    JOB_ROLE_IDS,
    KIN_RELATIONSHIPS,
    MAX_NOTE_WORDS,
    NOTE_SLOTS,
    RECORD_NUMBER_RANGE,
    SPAN_KINDS,
    Fragment,
    join,
    leaf,
    note_author_roles,
    plain,
    render,
    template_fields,
    word_count,
)
from .clinical_values import (
    ADULT_AGE_RANGE,
    ALCOHOL_UNIT_GRAMS,
    ALCOHOL_WEEKLY_BANDS,
    BMI_DRIFT_AGE_RANGE,
    BMI_DRIFT_PER_YEAR,
    BMI_LIMITS,
    BMI_MEAN,
    BMI_SD,
    BODY_PROFILES,
    CONDITION_LAB_EFFECTS,
    CONDITION_VITAL_EFFECTS,
    DEMOGRAPHIC_CONSTRAINTS,
    FLAG_LABEL_KEYS,
    HEIGHT_LOSS_CM_PER_YEAR_AFTER,
    LAB_DEFINITIONS,
    PATIENT_AGE_RANGE,
    PULSE_PRESSURE_RANGE_MMHG,
    SEVERITY_RESOLUTION,
    SEVERITY_TIERS,
    SEX_IDS,
    SEX_PROBABILITY_RESOLUTION,
    SEXES,
    VITAL_DEFINITIONS,
    age_bands_for,
    alcohol_category_key,
    flag_for,
    from_steps,
    is_paediatric_only,
    measurement_band,
    to_steps,
)
from .constants import (
    ALLERGIES,
    BLOOD_TYPES,
    BRAND_DRUG_NAMES,
    HOSPITAL_DEPARTMENTS,
    INSURANCE_PLANS,
    MEDICAL_JOB_TITLES,
    MEDICAL_PROCEDURES,
    NEXT_OF_KIN_RELATIONSHIPS,
    NON_DRUG_INTERVENTIONS,
    VITAL_SIGNS,
)
from .facility_names import FACILITIES
from .identifiers import NHS_TEST_RANGE_PREFIX, format_nhs_number, nhs_check_digit
from .note_templates import NOTE_LANGUAGE
from .prescribing import (
    DEFAULT_ORDER_COUNT_RANGE,
    DOSE_LADDERS,
    MEDICATION_STATUS_BANDS,
    frequency_label_key,
    route_label_key,
    status_label_key,
)
from .types import (
    AssessmentInstrument,
    AssessmentScore,
    BinarySex,
    BloodPressure,
    BodyMeasurements,
    ClinicalNote,
    DemographicConstraint,
    Direction,
    DiseaseData,
    DoseLadder,
    HealthcareFacility,
    LabDefinition,
    LabResult,
    MedicationOrder,
    NoteLanguage,
    NoteSpan,
    NoteSpanKind,
    Patient,
    PatientRecord,
    PatientScenario,
    Sex,
    VitalDefinition,
    VitalMeasurement,
)


class HealthcareProvider(BaseProvider):
    """Faker provider for generating healthcare/medical fake data.

    This provider generates correlated clinical data based on medical relationships
    between diseases, symptoms, medications, and ICD-10 codes.

    MEDICAL DISCLAIMER: This data is for TESTING AND DEVELOPMENT PURPOSES ONLY.
    It should NOT be used for actual medical diagnosis, treatment, or healthcare decisions.
    """

    _disease_correlations: dict[str, DiseaseData] | None = None
    _substance_ids: dict[str, str] | None = None
    _label_keys: dict[str, str] | None = None

    @property
    def disease_correlations(self) -> dict[str, DiseaseData]:
        """Lazy-loaded disease correlations data (locale-specific)."""
        if self._disease_correlations is None:
            self._disease_correlations = self._load_disease_correlations()
        return self._disease_correlations

    def _load_disease_correlations(self) -> dict[str, DiseaseData]:
        """Load disease correlations. Override in locale providers."""
        from .disease_correlations import DISEASE_CORRELATIONS

        return DISEASE_CORRELATIONS

    @property
    def diseases(self) -> tuple[str, ...]:
        """All disease names (derived from DISEASE_CORRELATIONS)."""
        return tuple(self.disease_correlations.keys())

    @property
    def icd10_codes(self) -> tuple[str, ...]:
        """All ICD-10 codes (derived from DISEASE_CORRELATIONS)."""
        codes = {data["icd10"] for data in self.disease_correlations.values()}
        return tuple(sorted(codes))

    @property
    def symptoms(self) -> tuple[str, ...]:
        """All unique symptoms across all diseases (derived from DISEASE_CORRELATIONS)."""
        all_symptoms: set[str] = set()
        for data in self.disease_correlations.values():
            all_symptoms.update(data["symptoms"])
        return tuple(sorted(all_symptoms))

    @property
    def generic_drugs(self) -> tuple[str, ...]:
        """All unique drugs (derived from DISEASE_CORRELATIONS).

        Non-drug interventions (surgery, devices, diets) are excluded: they belong in a
        condition's treatment list but not in the flat pool a consumer draws a medication
        column from. They are available separately via `interventions`.
        """
        interventions = set(self.non_drug_interventions)
        all_meds: set[str] = set()
        for data in self.disease_correlations.values():
            all_meds.update(data["medications"])
        return tuple(sorted(all_meds - interventions))

    @property
    def interventions(self) -> tuple[str, ...]:
        """All non-drug interventions this locale's catalog actually prescribes.

        Derived from DISEASE_CORRELATIONS by intersecting it with
        `non_drug_interventions`, so a declared intervention that no condition uses
        never shows up here.
        """
        declared = set(self.non_drug_interventions)
        present: set[str] = set()
        for data in self.disease_correlations.values():
            present.update(med for med in data["medications"] if med in declared)
        return tuple(sorted(present))

    @property
    def medical_specialties(self) -> tuple[str, ...]:
        """All unique medical specialties (derived from DISEASE_CORRELATIONS)."""
        specialties = {data["medical_specialty"] for data in self.disease_correlations.values()}
        return tuple(sorted(specialties))

    hospital_departments: ElementsType[str] = HOSPITAL_DEPARTMENTS

    blood_types: ElementsType[str] = BLOOD_TYPES

    allergies: ElementsType[str] = ALLERGIES

    medical_procedures: ElementsType[str] = MEDICAL_PROCEDURES

    insurance_plans: ElementsType[str] = INSURANCE_PLANS

    vital_signs: ElementsType[str] = VITAL_SIGNS

    non_drug_interventions: ElementsType[str] = NON_DRUG_INTERVENTIONS

    brand_drug_names: ElementsType[str] = BRAND_DRUG_NAMES

    # The display words for the measurement API — the ONE part of it that is translated.
    # Each locale provider overrides this with its own CLINICAL_LABELS.
    clinical_labels: Mapping[str, str] = CLINICAL_LABELS

    # ...and so is the name of a drug, which is why the dose ladders are keyed by a
    # locale-neutral substance ID and this maps that ID to the spelling this locale's
    # catalogue uses. Each locale provider overrides it with its own MEDICATION_NAMES.
    medication_names: Mapping[str, str] = MEDICATION_NAMES

    # ...and so are the words for clinical staff, next of kin and notes. The role and
    # relationship IDs, the note skeleton and the span kinds are locale-neutral, in
    # `clinical_notes.py`; each locale provider overrides these four with its own words
    # and its own screened facility list.
    medical_job_titles: Mapping[str, tuple[str, str, str]] = MEDICAL_JOB_TITLES
    next_of_kin_relationships: Mapping[str, str] = NEXT_OF_KIN_RELATIONSHIPS
    healthcare_facilities: tuple[tuple[str, str], ...] = FACILITIES
    note_language: NoteLanguage = NOTE_LANGUAGE

    # ...and the numbers are not. Units, reference intervals, bounds, dose ladders and
    # assessment ranges are the same in every language, so they are declared once in
    # `clinical_values.py`, `prescribing.py` and `assessments.py`, and deliberately NOT
    # redeclared per locale; see those modules' docstrings.
    vital_definitions: Mapping[str, VitalDefinition] = VITAL_DEFINITIONS
    lab_definitions: Mapping[str, LabDefinition] = LAB_DEFINITIONS
    dose_ladders: Mapping[str, DoseLadder] = DOSE_LADDERS
    assessment_instruments: Mapping[str, AssessmentInstrument] = ASSESSMENT_INSTRUMENTS

    def disease(self) -> str:
        """Return a random disease name."""
        return self.random_element(self.diseases)

    def icd10_code(self, disease: str | None = None) -> str:
        """Return an ICD-10 code.

        Args:
            disease: Optional disease name. If provided, returns the correct ICD-10 code for that disease.
                    If None, returns a random ICD-10 code.

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        if disease is None:
            return self.random_element(self.icd10_codes)
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        return self.disease_correlations[disease]["icd10"]

    def disease_medical_specialty(self) -> str:
        return self.random_element(self.medical_specialties)

    def hospital_department(self) -> str:
        return self.random_element(self.hospital_departments)

    def generic_drug(self) -> str:
        """Return a random generic drug name (never a non-drug intervention)."""
        return self.random_element(self.generic_drugs)

    def intervention(self) -> str:
        """Return a random non-drug intervention (a procedure, device, or lifestyle measure)."""
        return self.random_element(self.interventions)

    def brand_drug(self) -> str:
        """Return a fictitious brand-style drug name from the screened catalogue.

        The names in `brand_drug_names` are invented, built from the morphemes in
        `constants.py` by `scripts/generate_brand_names.py`, screened against WHO INN
        class stems, a real-product denylist, an offensive-substring list, and this
        package's own generic-drug catalogue, and then read by a human. That last step
        is only possible because the shipped set is ~250 names; it is not a trademark
        search, and it is accurate as of the date recorded in README.md.
        """
        return self.random_element(self.brand_drug_names)

    def symptom(self, disease: str | None = None) -> str:
        """Return a symptom.

        Args:
            disease: Optional disease name. If provided, returns a symptom associated with that disease.
                    If None, returns a random symptom.

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        if disease is None:
            return self.random_element(self.symptoms)
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        return self.random_element(self.disease_correlations[disease]["symptoms"])

    def disease_symptoms(self, disease: str, count: int = 3) -> list[str]:
        """Return multiple symptoms for a specific disease.

        Args:
            disease: Disease name to get symptoms for.
            count: Number of symptoms to return (1-5). Defaults to 3.
                  Will be capped at the number of available symptoms for the disease.

        Returns:
            List of symptom strings for the disease.

        Raises:
            ValueError: If disease is not found in correlations.
        """
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")

        disease_symptoms = self.disease_correlations[disease]["symptoms"]
        actual_count = min(count, len(disease_symptoms))
        return list(self.random_elements(disease_symptoms, length=actual_count, unique=True))

    def medication(self, disease: str | None = None) -> str:
        """Return a medication.

        Args:
            disease: Optional disease name. If provided, returns a treatment for that disease,
                    which may be a non-drug intervention if the condition prescribes one.
                    If None, returns a random drug (never a non-drug intervention).

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        if disease is None:
            return self.random_element(self.generic_drugs)
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        return self.random_element(self.disease_correlations[disease]["medications"])

    def medications(self, disease: str, count: int = 2) -> list[str]:
        """Return multiple medications for a specific disease.

        Args:
            disease: Disease name to get medications for.
            count: Number of medications to return. Defaults to 2.
                  Will be capped at the number of available medications for the disease.

        Returns:
            List of medication strings for the disease.

        Raises:
            ValueError: If disease is not found in correlations.
        """
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")

        disease_meds = self.disease_correlations[disease]["medications"]
        actual_count = min(count, len(disease_meds))
        return list(self.random_elements(disease_meds, length=actual_count, unique=True))

    def diseases_by_symptom(self, symptom: str) -> list[str]:
        """Return all diseases that have a specific symptom.

        Args:
            symptom: Symptom to search for.

        Returns:
            List of disease names that include this symptom.
        """
        return [disease_name for disease_name, data in self.disease_correlations.items() if symptom in data["symptoms"]]

    def patient_scenario(self, disease: str | None = None) -> PatientScenario:
        """Generate a complete patient scenario with correlated clinical data.

        Args:
            disease: Optional specific disease. If None, a random disease is selected.

        Returns:
            Dictionary containing:
                - disease: The disease name
                - icd10: The correct ICD-10 code
                - symptoms: List of 3-5 correlated symptoms (fewer only if the condition has fewer)
                - medications: List of 2-3 correlated medications (fewer only if the condition has fewer)
                - medical_specialty: The primary medical specialty

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        if disease is None:
            disease = self.disease()
        elif disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")

        disease_data = self.disease_correlations[disease]
        # Both ranges are clamped to what the condition actually has, so a condition with
        # fewer than three symptoms or a single medication cannot produce an empty randrange.
        available_symptoms = len(disease_data["symptoms"])
        available_meds = len(disease_data["medications"])
        num_symptoms = self.random_int(min=min(3, available_symptoms), max=min(5, available_symptoms))
        num_meds = self.random_int(min=min(2, available_meds), max=min(3, available_meds))

        return {
            "disease": disease,
            "icd10": disease_data["icd10"],
            "symptoms": self.disease_symptoms(disease, count=num_symptoms),
            "medications": self.medications(disease, count=num_meds),
            "medical_specialty": disease_data["medical_specialty"],
        }

    def blood_type(self) -> str:
        return self.random_element(self.blood_types)

    def allergy(self) -> str:
        return self.random_element(self.allergies)

    def medical_procedure(self) -> str:
        return self.random_element(self.medical_procedures)

    def insurance_plan(self) -> str:
        return self.random_element(self.insurance_plans)

    def vital_sign(self) -> str:
        """Return the NAME of a vital sign ('Heart Rate').

        For a name with a number attached, see `vital_sign_measurement()`.
        """
        return self.random_element(self.vital_signs)

    def diagnosis(self) -> str:
        """Return a diagnosis with correlated disease and ICD-10 code."""
        disease = self.disease()
        icd10 = self.icd10_code(disease=disease)
        return f"{disease} ({icd10})"

    # ----------------------------------------------------------------------------------
    # Measurements
    #
    # Everything below returns numbers rather than the name of a measurement, and every
    # number comes from this provider's own RNG (`random_int`, `generator.random`), so
    # two providers seeded alike produce identical records. The numeric tables are
    # locale-neutral (`clinical_values.py`); only the labels are translated.
    # ----------------------------------------------------------------------------------

    def _label(self, key: str) -> str:
        """Return this locale's display label for a locale-neutral clinical ID."""
        try:
            return self.clinical_labels[key]
        except KeyError:
            raise ValueError(f"No clinical label defined for '{key}' in this locale") from None

    def _disease_effects(self, disease: str | None, effects: Mapping[str, Mapping[str, Direction]]) -> Mapping[str, Direction]:
        """Return the measurement effects a condition has, keyed by measurement ID.

        Effects are keyed by ICD-10 code rather than by disease name, so one table
        correlates in all six locales.

        Raises:
            ValueError: If disease is given but not found in correlations. A condition
                that IS in the catalogue but has no entry in the effects table simply
                has no effects, and its measurements come out in range.
        """
        if disease is None:
            return {}
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        return effects.get(self.disease_correlations[disease]["icd10"], {})

    def _draw_steps(self, band: tuple[int, int], direction: Direction | None) -> int:
        """Draw a value, in quantisation steps, from a band of allowed values.

        In-range values are uniform across the reference interval. Abnormal ones are
        weighted towards the boundary they crossed — see SEVERITY_TIERS in
        `clinical_values.py` for why a flat draw is the wrong shape.
        """
        low, high = band
        if direction is None:
            return self.random_int(low, high)
        roll = self.random_int(1, 100)
        _, mildest, harshest = next((tier for tier in SEVERITY_TIERS if roll <= tier[0]), SEVERITY_TIERS[-1])
        severity = mildest + (harshest - mildest) * (self.random_int(0, SEVERITY_RESOLUTION) / SEVERITY_RESOLUTION)
        offset = round((high - low) * severity)
        return low + offset if direction == "high" else high - offset

    def _vital_definition(self, name: str) -> VitalDefinition:
        if name not in self.vital_definitions:
            raise ValueError(f"Unknown vital sign '{name}'; expected one of: {', '.join(self.vital_definitions)}")
        return self.vital_definitions[name]

    def blood_pressure(self, disease: str | None = None) -> BloodPressure:
        """Return a blood-pressure reading in mmHg.

        Systolic is ALWAYS greater than diastolic, by at least the minimum plausible
        pulse pressure, because the two are not drawn independently: the diastolic
        pressure is drawn first and the systolic derived from it through a pulse
        pressure of 30-55 mmHg. Two independent draws from two overlapping ranges hand
        you a systolic of 92 under a diastolic of 95 on some seed, which is the sort of
        value that only shows up in a consumer's test suite months later.

        Args:
            disease: Optional disease name. A condition that raises blood pressure
                (hypertension, pre-eclampsia) puts both numbers above the reference
                range; the invariant still holds.

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        effects = self._disease_effects(disease, CONDITION_VITAL_EFFECTS)
        diastolic_definition = self._vital_definition("diastolic_bp")
        systolic_definition = self._vital_definition("systolic_bp")
        decimals = diastolic_definition["decimals"]

        diastolic_band = measurement_band(
            diastolic_definition["low"],
            diastolic_definition["high"],
            diastolic_definition["min_value"],
            diastolic_definition["max_value"],
            decimals,
            effects.get("diastolic_bp"),
        )
        systolic_band = measurement_band(
            systolic_definition["low"],
            systolic_definition["high"],
            systolic_definition["min_value"],
            systolic_definition["max_value"],
            decimals,
            effects.get("systolic_bp"),
        )

        diastolic = self._draw_steps(diastolic_band, effects.get("diastolic_bp"))
        # The pulse pressure is widened only as far as it must be to reach the systolic
        # band. Where the two cannot both be satisfied the pulse pressure wins, because
        # a physiologically impossible pair is a worse record than a systolic a few mmHg
        # outside its band.
        minimum = max(PULSE_PRESSURE_RANGE_MMHG[0], systolic_band[0] - diastolic)
        maximum = max(minimum, min(PULSE_PRESSURE_RANGE_MMHG[1], systolic_band[1] - diastolic))
        systolic = diastolic + self.random_int(minimum, maximum)

        return {"systolic": int(from_steps(systolic, decimals)), "diastolic": int(from_steps(diastolic, decimals)), "unit": systolic_definition["unit"]}

    def vital_sign_measurement(self, name: str | None = None, disease: str | None = None) -> VitalMeasurement:
        """Return one measured vital sign: a localized name, a number, and its unit.

        Args:
            name: Optional vital-sign ID — a locale-neutral key of `vital_definitions`
                such as `'heart_rate'`, NOT a display label. If None, one is chosen at
                random, preferring the signs the given disease actually affects.
            disease: Optional disease name. A sign this condition is known to move lands
                outside its reference range in that direction; every other sign lands
                inside it.

        Raises:
            ValueError: If the vital sign ID or the disease is unknown.
        """
        effects = self._disease_effects(disease, CONDITION_VITAL_EFFECTS)
        if name is None:
            name = self.random_element(tuple(effects) if effects else tuple(self.vital_definitions))
        definition = self._vital_definition(name)
        direction = effects.get(name)
        decimals = definition["decimals"]
        band = measurement_band(definition["low"], definition["high"], definition["min_value"], definition["max_value"], decimals, direction)
        return {"name": self._label(name), "value": from_steps(self._draw_steps(band, direction), decimals), "unit": definition["unit"]}

    def vital_sign_measurements(self, disease: str | None = None) -> list[VitalMeasurement]:
        """Return one measurement for every vital sign, as a set of observations.

        Named `vital_sign_measurements` and not `vital_signs` because `vital_signs` is
        already the tuple of vital-sign NAMES that `vital_sign()` draws from, and that
        API predates this one.

        The blood pressure comes from `blood_pressure()`, so the systolic and diastolic
        entries in the returned list are a coherent pair rather than two loose numbers.

        Args:
            disease: Optional disease name; the signs that condition affects land
                outside their reference ranges.

        Raises:
            ValueError: If disease is given but not found in correlations.
        """
        pressure = self.blood_pressure(disease=disease)
        measurements: list[VitalMeasurement] = [
            {"name": self._label("systolic_bp"), "value": pressure["systolic"], "unit": pressure["unit"]},
            {"name": self._label("diastolic_bp"), "value": pressure["diastolic"], "unit": pressure["unit"]},
        ]
        measurements.extend(self.vital_sign_measurement(name=name, disease=disease) for name in self.vital_definitions if name not in ("systolic_bp", "diastolic_bp"))
        return measurements

    def body_measurements(self, sex: str | None = None, age: int | None = None) -> BodyMeasurements:
        """Return an adult's height, weight, and the BMI computed from the two.

        The BMI is never drawn independently: a height, a weight and a BMI that
        disagree is the same class of defect as a diagnosis whose ICD-10 code belongs to
        another condition. Weight is derived from a drawn BMI and the drawn height, then
        the returned BMI is recomputed from the rounded numbers actually returned.

        Args:
            sex: `'male'` or `'female'` (case-insensitive), selecting which
                anthropometric profile to draw from; random if None. `'x'` (a patient
                recorded as neither) draws from one of those two profiles, chosen at
                random, because there is no third anthropometric reference to draw from.
            age: Adult age in years, used to shift the height and BMI means slightly;
                random if None.

        Raises:
            ValueError: If sex is not one of the profiles, or age is outside the adult
                range. Paediatric anthropometry needs real growth references
                (WHO/CDC growth charts) rather than an extrapolated adult curve, so this
                method refuses the age rather than inventing a child.
        """
        if sex is None:
            profile_sex: str = self.random_element(tuple(BODY_PROFILES))
        else:
            requested = self._sex_id(sex)
            profile_sex = self.random_element(SEXES) if requested == "x" else requested
        minimum_age, maximum_age = ADULT_AGE_RANGE
        if age is None:
            age = self.random_int(minimum_age, maximum_age)
        elif not minimum_age <= age <= maximum_age:
            raise ValueError(f"Age {age} is outside the adult range {minimum_age}-{maximum_age} this method models")

        profile = BODY_PROFILES[cast(BinarySex, profile_sex)]
        from_age, cm_per_year = HEIGHT_LOSS_CM_PER_YEAR_AFTER
        height = self.generator.random.gauss(profile["height_mean_cm"], profile["height_sd_cm"]) - max(0, age - from_age) * cm_per_year
        height_cm = round(min(max(height, profile["height_min_cm"]), profile["height_max_cm"]), 1)

        youngest, oldest = BMI_DRIFT_AGE_RANGE
        mean_bmi = BMI_MEAN + (min(max(age, youngest), oldest) - 40) * BMI_DRIFT_PER_YEAR
        bmi = min(max(self.generator.random.gauss(mean_bmi, BMI_SD), BMI_LIMITS[0]), BMI_LIMITS[1])

        metres = height_cm / 100
        weight_kg = round(bmi * metres**2, 1)
        return {"height_cm": height_cm, "weight_kg": weight_kg, "bmi": round(weight_kg / metres**2, 1)}

    def alcohol_units_per_week(self) -> int:
        """Return self-reported weekly alcohol consumption in UK units.

        One UK unit is 10 mL (8 g) of pure ethanol — a US standard drink is 1.75 of
        them. The distribution is deliberately skewed the way survey data is: about a
        fifth of adults report none at all, most drinkers stay inside the 14-unit UK
        low-risk guideline, and a long tail runs well past it. `0` is a legitimate,
        common return value.
        """
        roll = self.random_int(1, 100)
        _, low, high = next((band for band in ALCOHOL_WEEKLY_BANDS if roll <= band[0]), ALCOHOL_WEEKLY_BANDS[-1])
        return self.random_int(low, high)

    def alcohol_intake_category(self, units: int | None = None) -> str:
        """Return the localized risk category for a weekly alcohol intake.

        Bands follow the UK Chief Medical Officers' 2016 guidelines: none, low risk
        (1-14 units), increasing risk (15-35), higher risk (above 35).

        Args:
            units: Weekly units to categorize; drawn from
                `alcohol_units_per_week()` if None.

        Raises:
            ValueError: If units is negative.
        """
        if units is None:
            units = self.alcohol_units_per_week()
        return self._label(alcohol_category_key(units))

    def alcohol_history(self, units: int | None = None) -> str:
        """Return an alcohol history as a note writes it ("EtOH 14 u/wk (Moderate)").

        One of this locale's note phrasings, with the weekly units, the grams where the
        locale counts in grams, and the intake band agreeing with each other. It is the
        line `clinical_note()` writes, on its own.

        Args:
            units: Weekly UK units; drawn from `alcohol_units_per_week()` if None. Zero
                gives a non-drinker's line.

        Raises:
            ValueError: If units is negative.
        """
        if units is None:
            units = self.alcohol_units_per_week()
        elif units < 0:
            raise ValueError(f"units must not be negative, got {units}")
        template = self.random_element(self.note_language["templates"]["alcohol" if units else "alcohol_none"])
        return render(template, self._alcohol_fragments(units)).text

    def _alcohol_fragments(self, units: int) -> dict[str, Fragment]:
        return {
            "alcohol_units": leaf("alcohol_units", str(units)),
            "alcohol_grams": leaf("alcohol_grams", str(round(units * ALCOHOL_UNIT_GRAMS))),
            "alcohol_category": leaf("alcohol_category", self.alcohol_intake_category(units)),
        }

    def lab_result(self, analyte: str | None = None, disease: str | None = None) -> LabResult:
        """Return one laboratory result, flagged against its reference interval.

        `flag` always agrees with `value`: it is derived from the same comparison, not
        drawn separately.

        Args:
            analyte: Optional analyte ID — a locale-neutral key of `lab_definitions`
                such as `'hba1c'`, NOT a display label. If None, one is chosen at
                random, preferring the analytes the given disease actually moves (as
                `symptom(disease=...)` returns a symptom OF that disease).
            disease: Optional disease name. An analyte this condition is known to move
                lands outside the reference interval in that direction, with the flag to
                match; every other analyte lands inside it.

        Raises:
            ValueError: If the analyte or the disease is unknown. Neither falls back to
                an uncorrelated draw — a caller who asked about one condition would
                silently receive another's numbers.
        """
        effects = self._disease_effects(disease, CONDITION_LAB_EFFECTS)
        if analyte is None:
            analyte = self.random_element(tuple(effects) if effects else tuple(self.lab_definitions))
        elif analyte not in self.lab_definitions:
            raise ValueError(f"Unknown analyte '{analyte}'; expected one of: {', '.join(self.lab_definitions)}")

        definition = self.lab_definitions[analyte]
        direction = effects.get(analyte)
        decimals = definition["decimals"]
        reference_low = to_steps(definition["ref_low"], decimals)
        reference_high = to_steps(definition["ref_high"], decimals)
        band = measurement_band(definition["ref_low"], definition["ref_high"], definition["min_value"], definition["max_value"], decimals, direction)
        value = self._draw_steps(band, direction)

        return {
            "analyte": self._label(analyte),
            "value": from_steps(value, decimals),
            "unit": definition["unit"],
            "reference_low": from_steps(reference_low, decimals),
            "reference_high": from_steps(reference_high, decimals),
            "flag": self._label(FLAG_LABEL_KEYS[flag_for(value, reference_low, reference_high)]),
        }

    def lab_panel(self, disease: str | None = None, size: int | None = None) -> list[LabResult]:
        """Return a panel of distinct laboratory results, in report order.

        Every analyte the condition moves is included, so the correlation is visible in
        the panel rather than left to chance, and the rest of the panel is filled with
        analytes that come back in range.

        Args:
            disease: Optional disease name; its affected analytes are always present and
                always flagged.
            size: Number of results (4-8 if None). Must be at least the number of
                analytes the condition pins, and no more than the number defined.

        Raises:
            ValueError: If disease is unknown, or size is out of range or too small to
                carry the condition's own analytes — truncating those would hand back a
                panel that quietly contradicts the diagnosis.
        """
        effects = self._disease_effects(disease, CONDITION_LAB_EFFECTS)
        pinned = tuple(effects)
        if size is None:
            size = max(len(pinned), self.random_int(4, 8))
        elif not 1 <= size <= len(self.lab_definitions):
            raise ValueError(f"size must be between 1 and {len(self.lab_definitions)}, got {size}")
        elif size < len(pinned):
            raise ValueError(f"Disease '{disease}' correlates with {len(pinned)} analytes; size must be at least {len(pinned)}, got {size}")

        unaffected = [analyte for analyte in self.lab_definitions if analyte not in effects]
        filler = self.random_elements(unaffected, length=size - len(pinned), unique=True) if size > len(pinned) else []
        chosen = {*pinned, *filler}
        # Iterated in definition order, never in set order, so the panel is stable under
        # PYTHONHASHSEED and a seeded run is reproducible.
        return [self.lab_result(analyte=analyte, disease=disease) for analyte in self.lab_definitions if analyte in chosen]

    # ----------------------------------------------------------------------------------
    # Medication orders
    # ----------------------------------------------------------------------------------

    @property
    def substance_ids(self) -> Mapping[str, str]:
        """This locale's medication names mapped back to their locale-neutral IDs.

        Derived from `medication_names`, so a locale declares the mapping once and in one
        direction. Cached per instance because a record builds several orders.
        """
        if self._substance_ids is None:
            self._substance_ids = {name: substance for substance, name in self.medication_names.items()}
        return self._substance_ids

    def _orderable_medications(self, disease: str | None) -> list[tuple[str, str | None]]:
        """(medication name, substance ID or None) pairs an order may be written for.

        Without a disease the pool is the substances that HAVE a dose ladder, so an order
        drawn at random always carries a dose. With one it is that condition's own
        treatments, preferring the ones with a ladder — the same shape as
        `lab_result(disease=...)`, which prefers the analytes that condition moves.

        Non-drug treatments (surgery, a device, a diet, "No Medications") are excluded:
        they are legitimate entries in a condition's `medications`, but a dose, a route
        and a frequency for "Surgery" would be nonsense. `intervention()` exposes them.
        """
        if disease is None:
            return [(name, substance) for substance, name in self.medication_names.items()]
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        interventions = set(self.non_drug_interventions)
        drugs = [medication for medication in self.disease_correlations[disease]["medications"] if medication not in interventions]
        dosed = [(medication, self.substance_ids[medication]) for medication in drugs if medication in self.substance_ids]
        return dosed or [(medication, None) for medication in drugs]

    def _medication_order(self, medication: str, substance: str | None) -> MedicationOrder:
        """Build one order, dosing it only if this substance has a ladder."""
        roll = self.random_int(1, 100)
        status = next((band[1] for band in MEDICATION_STATUS_BANDS if roll <= band[0]), MEDICATION_STATUS_BANDS[-1][1])
        order: MedicationOrder = {
            "medication": medication,
            "dose": None,
            "unit": None,
            "route": None,
            "frequency": None,
            "status": self._label(status_label_key(status)),
        }
        if substance is None or substance not in self.dose_ladders:
            return order
        ladder = self.dose_ladders[substance]
        order["dose"] = self.random_element(ladder["doses"])
        order["unit"] = ladder["unit"]
        order["route"] = self._label(route_label_key(ladder["route"]))
        order["frequency"] = self._label(frequency_label_key(self.random_element(ladder["frequencies"])))
        return order

    def medication_order(self, disease: str | None = None) -> MedicationOrder:
        """Return one prescribed medication with its dose, route, frequency and status.

        `status` is `past`, `current` or `future` in this locale's words: a record needs
        the medications a patient used to take and is booked to start, not only the ones
        they take today.

        The dose is never a random milligram figure. It is drawn from the dispensed
        strengths of that substance (`faker_healthcare/prescribing.py`), and the route and
        frequency come from the same ladder, so insulin is subcutaneous and methotrexate
        is weekly. A substance with no ladder — a drug class such as "Antibiotics", or a
        cytotoxic whose real dose is body-surface-area based — returns `None` for the
        dose, the unit, the route and the frequency rather than an invented number.

        Args:
            disease: Optional disease name. The order is then one of that condition's own
                treatments, preferring the ones this package can dose.

        Raises:
            ValueError: If disease is given but not found in correlations, or if the
                condition prescribes no drug at all (cataracts, whose treatments are
                surgery, glasses and magnifiers).
        """
        pool = self._orderable_medications(disease)
        if not pool:
            raise ValueError(f"Disease '{disease}' prescribes no drug, only non-drug interventions; use intervention() or medications()")
        return self._medication_order(*self.random_element(pool))

    def medication_orders(self, disease: str | None = None, count: int | None = None) -> list[MedicationOrder]:
        """Return several distinct medication orders, as a medication list.

        Distinct: no substance appears twice, because a record listing metformin twice
        with two different doses is a record nobody would print.

        Args:
            disease: Optional disease name; the orders are then that condition's own
                treatments.
            count: How many orders (1-4 if None), capped at the number of distinct
                medications available.

        Returns:
            A list, **empty** for a condition that prescribes no drug at all — the honest
            answer, and the reason this method does not raise where `medication_order()`
            does.

        Raises:
            ValueError: If disease is given but not found in correlations, or count is
                below 1.
        """
        if count is not None and count < 1:
            raise ValueError(f"count must be at least 1, got {count}")
        pool = self._orderable_medications(disease)
        if not pool:
            return []
        if count is None:
            count = self.random_int(*DEFAULT_ORDER_COUNT_RANGE)
        chosen = self.random_elements(pool, length=min(count, len(pool)), unique=True)
        return [self._medication_order(medication, substance) for medication, substance in chosen]

    # ----------------------------------------------------------------------------------
    # Assessment scores
    #
    # A score, its maximum, and its severity band — never the instrument's items. See
    # `faker_healthcare/assessments.py` for why that boundary exists.
    # ----------------------------------------------------------------------------------

    def _draw_assessment_score(self, low: int, high: int, worst_at_high: bool) -> int:
        """Draw a score in [low, high], weighted towards the healthy end of that band.

        `worst_at_high` says which end is which, and is what makes the MMSE work: 30 is
        a normal examination there, so its scores cluster at the top of the band while a
        PHQ-9's cluster at the bottom.
        """
        roll = self.random_int(1, 100)
        _, mildest, harshest = next((tier for tier in ASSESSMENT_SEVERITY_TIERS if roll <= tier[0]), ASSESSMENT_SEVERITY_TIERS[-1])
        severity = mildest + (harshest - mildest) * (self.random_int(0, SEVERITY_RESOLUTION) / SEVERITY_RESOLUTION)
        offset = round((high - low) * severity)
        return low + offset if worst_at_high else high - offset

    def assessment_score(self, instrument: str | None = None, disease: str | None = None) -> AssessmentScore:
        """Return one scored assessment: instrument, score, maximum, severity band.

        Four fields, deliberately. The instrument's items, questions, response options
        and scoring instructions are NOT reproduced anywhere in this package, and must
        never be added: most of these instruments are under active copyright, while a
        score is a number about a fictional patient. `faker_healthcare/assessments.py`
        states the boundary in full.

        The instrument name is not translated — PHQ-9 is PHQ-9 in every language — but
        the severity band is, like every other display word the measurement API returns.

        Args:
            instrument: Optional instrument ID: `'phq9'`, `'gad7'`, `'mmse'`, `'madrs'`,
                `'audit_c'` or `'cage'`. Random if None, preferring the instruments the
                given condition is actually rated with.
            disease: Optional disease name. A condition this package associates with the
                instrument scores at or past that instrument's published cut-off — below
                it for the MMSE, where a low score is the abnormal one — so a depression
                record does not come back with a PHQ-9 of 2.

        Raises:
            ValueError: If the instrument or the disease is unknown.
        """
        correlated: tuple[str, ...] = ()
        if disease is not None:
            if disease not in self.disease_correlations:
                raise ValueError(f"Disease '{disease}' not found in disease correlations")
            correlated = CONDITION_ASSESSMENTS.get(self.disease_correlations[disease]["icd10"], ())
        if instrument is None:
            instrument = self.random_element(correlated or tuple(self.assessment_instruments))
        elif instrument not in self.assessment_instruments:
            raise ValueError(f"Unknown assessment instrument '{instrument}'; expected one of: {', '.join(self.assessment_instruments)}")

        definition = self.assessment_instruments[instrument]
        worst_at_high = definition["higher_is_worse"]
        if instrument in correlated:
            # Land in the clinically significant part of the scale, which is above the
            # cut-off for every instrument here except the MMSE, where it is below.
            band = (definition["significant_from"], definition["max_score"]) if worst_at_high else (0, definition["significant_from"])
        else:
            band = (0, definition["max_score"])
        score = self._draw_assessment_score(band[0], band[1], worst_at_high)

        return {
            "instrument": definition["name"],
            "score": score,
            "max_score": definition["max_score"],
            "severity": self._label(band_label_key(instrument, score)),
        }

    # ----------------------------------------------------------------------------------
    # Identifiers
    # ----------------------------------------------------------------------------------

    def nhs_number(self, official_test_range: bool = True) -> str:
        """Return an NHS Number: ten digits, Modulus 11 valid, grouped 3-3-4.

        Defaults to the **999 range NHS England reserves for testing**, so a generated
        number can never be a real patient's. `official_test_range=False` draws from the
        full range: it produces numbers indistinguishable from issued ones, which is
        occasionally what you need and always something to opt into deliberately. See
        `faker_healthcare/identifiers.py` for the algorithm and the specification it
        comes from.
        """
        while True:
            leading = NHS_TEST_RANGE_PREFIX if official_test_range else str(self.random_int(1, 9))
            stem = leading + "".join(str(self.random_int(0, 9)) for _ in range(9 - len(leading)))
            check_digit = nhs_check_digit(stem)
            # Step 6 of the specification: a stem whose check digit works out to 10 is
            # never issued, so it is redrawn rather than truncated into a valid-looking
            # number that no validator would accept.
            if check_digit < 10:
                return format_nhs_number(stem + str(check_digit))

    # ----------------------------------------------------------------------------------
    # Correlated patients and records
    # ----------------------------------------------------------------------------------

    def _constraint(self, code: str) -> DemographicConstraint:
        return DEMOGRAPHIC_CONSTRAINTS.get(code, {})

    def _birth_date(self, age: int, reference_date: date) -> date:
        """Draw a date of birth that makes someone exactly `age` on `reference_date`."""
        newest = _shift_years(reference_date, age)
        oldest = _shift_years(reference_date, age + 1) + timedelta(days=1)
        return oldest + timedelta(days=self.random_int(0, (newest - oldest).days))

    def _sex(self, constraint: DemographicConstraint) -> Sex:
        """Draw a sex at the strength the condition's constraint states.

        A `sex` lock is absolute. A `female_probability` weighting is a share, drawn in
        whole thousandths so the branch is decided by integer arithmetic on the
        provider's own RNG. Neither key means an even split, which is the honest answer
        for a condition nobody has a sourced ratio for.
        """
        if "sex" in constraint:
            return constraint["sex"]
        probability = constraint.get("female_probability")
        if probability is None:
            sex: Sex = self.random_element(SEXES)
            return sex
        return "female" if self.random_int(1, SEX_PROBABILITY_RESOLUTION) <= round(probability * SEX_PROBABILITY_RESOLUTION) else "male"

    def _age(self, constraint: DemographicConstraint, age_range: tuple[int, int]) -> int:
        """Draw an age from the condition's age bands, clipped to `age_range`.

        A condition with no age shape has exactly one band, and is drawn from directly:
        one uniform draw, the same single call to the same RNG as before this method
        learned about bands.
        """
        bands = age_bands_for(constraint, age_range)
        lowest, highest = bands[0][1], bands[0][2]
        if len(bands) > 1:
            roll = self.random_int(1, sum(weight for weight, _, _ in bands))
            for weight, band_lowest, band_highest in bands:
                lowest, highest = band_lowest, band_highest
                roll -= weight
                if roll <= 0:
                    break
        return self.random_int(lowest, highest)

    def _demographics(self, code: str, age_range: tuple[int, int], reference_date: date | None, sex: Sex | None = None) -> tuple[Sex, int, date]:
        """Draw a sex, an age and a date of birth that satisfy a condition's constraint.

        A `sex` the caller asked for is used as given (it has been checked against the
        condition's lock already) and nothing is drawn for it.
        """
        constraint = self._constraint(code)
        if sex is None:
            sex = self._sex(constraint)
        age = self._age(constraint, age_range)
        return sex, age, self._birth_date(age, reference_date or date.today())

    def _sex_id(self, sex: object) -> Sex:
        """Validate a sex ID case-insensitively, drawing nothing: `'male'`, `'female'` or `'x'`."""
        lowered = sex.lower() if isinstance(sex, str) else sex
        if lowered not in SEX_IDS:
            raise ValueError(f"Unknown sex '{sex}'; expected one of: {', '.join(SEX_IDS)}")
        return cast(Sex, lowered)

    def _allows_sex(self, code: str, sex: Sex) -> bool:
        """Whether a condition can occur in a patient of this sex: only a lock excludes one."""
        locked = self._constraint(code).get("sex")
        return locked is None or locked == sex

    def _check_sex_allowed(self, disease: str, code: str, sex: Sex) -> None:
        """Refuse a sex the condition is locked against, rather than returning a contradiction."""
        if not self._allows_sex(code, sex):
            raise ValueError(f"Disease '{disease}' ({code}) occurs only in {self._constraint(code)['sex']} patients; it cannot be given to a patient of sex '{sex}'")

    def _diseases_allowing(self, sex: Sex | None, adult: bool) -> list[str]:
        """The conditions a draw may pick: every one (or every adult one) that allows the sex."""
        return [name for name, data in self.disease_correlations.items() if (not adult or not is_paediatric_only(data["icd10"])) and (sex is None or self._allows_sex(data["icd10"], sex))]

    def patient(self, disease: str | None = None, reference_date: date | None = None, sex: str | None = None) -> Patient:
        """Return a patient scenario with demographics the condition actually allows.

        The catalogue has female-only conditions (preeclampsia, endometriosis, PCOS),
        male-only ones (prostate cancer, benign prostatic hyperplasia) and conditions of
        early childhood (croup, bronchiolitis). Drawing a sex and an age beside a
        diagnosis without consulting them is how a male preeclampsia patient reaches a
        test suite; `clinical_values.DEMOGRAPHIC_CONSTRAINTS` is what this method
        consults, and it is keyed by ICD-10 code so it holds in all six languages.

        Skew is honoured as well as prohibition. A condition may weight the sex rather
        than lock it — breast cancer comes out 99% female, because male breast cancer is
        real and is about 1% of cases — and may shape the age rather than bound it, so
        cystic fibrosis is lifelong without generating uniformly many eighty-year-olds.
        Every weight in that table cites the published figure it came from.

        `sex` is a locale-neutral ID (`'male'` / `'female'`) rather than a display word,
        because it is also the argument `body_measurements(sex=...)` takes. A default draw
        only ever returns those two; `'x'`, a patient recorded as neither, is returned only
        when the caller asks for it with `sex='x'`.

        Args:
            disease: Optional disease name; random if None.
            reference_date: The date `age` is correct on, and therefore the date
                `date_of_birth` is computed against. Defaults to today — the one clock
                read in this package, deliberately isolated here and overridable, so a
                fixture that must be byte-identical next year can pin it.
            sex: Optional `'male'`, `'female'` or `'x'` (case-insensitive). The patient
                gets that sex instead of a drawn one, and a random disease is drawn only
                from the conditions that sex can have: a condition locked to one sex
                (preeclampsia, prostate cancer) is never given to the other or to `'x'`,
                while a weighted one (breast cancer) is open to all three. Drawn from the
                condition's own weighting if None.

        Raises:
            ValueError: If disease is given but not found in correlations, sex is not one
                of the IDs above, or the condition is locked to a different sex.
        """
        requested = None if sex is None else self._sex_id(sex)
        if requested is not None:
            if disease is None:
                disease = self.random_element(self._diseases_allowing(requested, adult=False))
            elif disease not in self.disease_correlations:
                raise ValueError(f"Disease '{disease}' not found in disease correlations")
            else:
                self._check_sex_allowed(disease, self.disease_correlations[disease]["icd10"], requested)
        scenario = self.patient_scenario(disease=disease)
        drawn_sex, age, date_of_birth = self._demographics(scenario["icd10"], PATIENT_AGE_RANGE, reference_date, requested)
        return {**scenario, "sex": drawn_sex, "age": age, "date_of_birth": date_of_birth}

    def patient_record(self, disease: str | None = None, reference_date: date | None = None, sex: str | None = None) -> PatientRecord:
        """Return a complete correlated record: the whole package in one call.

        Demographics that satisfy the condition's constraints, the scenario (symptoms,
        medications, ICD-10 code, specialty), a full set of vital signs, a laboratory
        panel, medication orders, and — only for a condition this package scores, meaning
        a psychiatric one or Alzheimer's disease — an assessment. Everything in it agrees
        with the diagnosis and with everything else in it.

        **Adults only**, which is the same limit `body_measurements()` states: the
        reference intervals, the dose ladders and the anthropometry in this package are
        adult data, and a two-year-old's normal heart rate is not 60-100/min. A
        paediatric-only condition therefore raises rather than being given an adult
        record, and `disease=None` draws only from conditions an adult can have. Use
        `patient()` for demographics at any age.

        Args:
            disease: Optional disease name; a random adult condition if None.
            reference_date: As for `patient()`.
            sex: As for `patient()`: `'male'`, `'female'` or `'x'`, which restricts a
                random disease to the conditions that sex can have.

        Raises:
            ValueError: If disease is not in correlations, or is paediatric-only, sex is
                not a sex ID, or the condition is locked to a different sex.
        """
        requested = None if sex is None else self._sex_id(sex)
        if disease is None:
            disease = self.random_element(self._diseases_allowing(requested, adult=True))
        elif disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")

        code = self.disease_correlations[disease]["icd10"]
        if is_paediatric_only(code):
            raise ValueError(f"Disease '{disease}' occurs only in children, and this package's reference data is adult; use patient() for its demographics")
        if requested is not None:
            self._check_sex_allowed(disease, code, requested)

        scenario = self.patient_scenario(disease=disease)
        drawn_sex, age, date_of_birth = self._demographics(code, (ADULT_AGE_RANGE[0], PATIENT_AGE_RANGE[1]), reference_date, requested)
        record: PatientRecord = {
            **scenario,
            "sex": drawn_sex,
            "age": age,
            "date_of_birth": date_of_birth,
            "vital_signs": self.vital_sign_measurements(disease=disease),
            "lab_panel": self.lab_panel(disease=disease),
            "medication_orders": self.medication_orders(disease=disease),
        }
        if _is_scored(code):
            record["assessment"] = self.assessment_score(disease=disease)
        return record

    # ----------------------------------------------------------------------------------
    # Clinical staff, next of kin and facilities
    #
    # The role and relationship IDs are locale-neutral (`clinical_notes.py`); the words
    # are this locale's. A facility name comes from the screened list that
    # `scripts/generate_facility_names.py` writes, never from Faker's city provider,
    # which returns real cities in several locales.
    # ----------------------------------------------------------------------------------

    def _sex_argument(self, sex: str | None) -> Sex:
        """Validate a `sex=` argument, or draw one; the same IDs `patient()` returns.

        A draw is between `'male'` and `'female'` only, exactly as before `'x'` existed.
        """
        if sex is None:
            drawn: Sex = self.random_element(SEXES)
            return drawn
        return self._sex_id(sex)

    def medical_job_title(self, role: str | None = None, sex: str | None = None) -> str:
        """Return a clinical staff job title as this locale's health system writes it.

        Consultants by specialty, a doctor in specialty training, a GP, nurses, a midwife
        and the allied health professions — "Consultant Psychiatrist", "Oberärztin
        Kardiologie", "Enfermero", "主治医师"-style titles from the country's own grades.

        Args:
            role: Optional role ID from `clinical_notes.JOB_ROLE_IDS`, such as
                `'consultant_psychiatrist'` or `'staff_nurse'`; random if None.
            sex: `'female'` or `'male'` (case-insensitive), the holder's sex, which picks
                the inflected form in the languages that have one (Oberärztin/Oberarzt);
                random between those two if None. English titles do not inflect. `'x'`
                picks the neutral form: the language's established gender-neutral title
                where there is one (Pflegefachperson, Psiquiatra), otherwise the form that
                country's health services use generically (Oberarzt, Enfermero).

        Raises:
            ValueError: If the role or the sex is unknown.
        """
        if role is None:
            role = self.random_element(JOB_ROLE_IDS)
        elif role not in JOB_ROLE_IDS:
            raise ValueError(f"Unknown job role '{role}'; expected one of: {', '.join(JOB_ROLE_IDS)}")
        female, male, neutral = self.medical_job_titles[role]
        holder = self._sex_argument(sex)
        return female if holder == "female" else male if holder == "male" else neutral

    def _kin_relationship_id(self, patient_age: int | None) -> str:
        if patient_age is None:
            return self.random_element(tuple(KIN_RELATIONSHIPS))
        if patient_age < 0:
            raise ValueError(f"patient_age must not be negative, got {patient_age}")
        pool = [
            relationship for relationship, rule in KIN_RELATIONSHIPS.items() if rule["min_patient_age"] <= patient_age and (rule["max_patient_age"] is None or patient_age <= rule["max_patient_age"])
        ]
        return self.random_element(pool)

    def next_of_kin_relationship(self, patient_age: int | None = None) -> str:
        """Return how a relative or carer is related to the patient ("Daughter", "Hija").

        In the form a record field uses, so it reads correctly on its own.

        Args:
            patient_age: Optional age of the patient, in years. Restricts the draw to
                relationships that fit it: nobody of 85 is brought in by their mother,
                and nobody of 20 by an adult grandchild (see
                `clinical_notes.KIN_RELATIONSHIPS`). Random over all of them if None.

        Raises:
            ValueError: If patient_age is negative.
        """
        return self.next_of_kin_relationships[self._kin_relationship_id(patient_age)]

    def healthcare_facility_name(self) -> str:
        """Return a fictional facility name from the screened list.

        Hospital, community hospital, health centre, practice and mental-health unit
        styles, named the way that country names them ("Klinikum Tannwalde",
        "Centro de Salud Peñaserena"). See `scripts/generate_facility_names.py` for the
        screens and for what the review did and did not cover.
        """
        name: str = self.random_element(self.healthcare_facilities)[0]
        return name

    def healthcare_facility(self) -> HealthcareFacility:
        """Return a fictional facility and its postal address, in the same town.

        The address is a street address and postcode from Faker's address provider for
        the generator's locale, laid out the way this locale writes an address, with the
        facility's fictional town as the town — so "Klinikum Tannwalde" is not addressed
        to Munich.
        """
        name, place = self.random_element(self.healthcare_facilities)
        address = self.note_language["facility_address"].format(street_address=self.generator.street_address().strip(), postcode=self.generator.postcode(), place=place)
        return {"name": name, "address": address}

    def healthcare_facility_address(self) -> str:
        """Return a facility's name and postal address as one multi-line string.

        The form a letterhead or an address block takes, the name on the first line:
        `healthcare_facility()` joined, for code that wants the text rather than the parts.
        """
        facility = self.healthcare_facility()
        return f"{facility['name']}\n{facility['address']}"

    # ----------------------------------------------------------------------------------
    # Free-text clinical notes
    #
    # Every value is rendered into the text through `clinical_notes.render()`, which
    # records where it landed, so the returned spans are exact by construction.
    # ----------------------------------------------------------------------------------

    def _label_id(self, label: str, prefix: str) -> str:
        """Map one of this locale's display labels back to its locale-neutral ID.

        Raises:
            ValueError: If the label is not one of this locale's labels of that kind —
                which is what a record generated by another locale's provider looks like.
        """
        if self._label_keys is None:
            self._label_keys = {value: key for key, value in self.clinical_labels.items()}
        key = self._label_keys.get(label)
        if key is None or not key.startswith(prefix):
            raise ValueError(f"'{label}' is not a label this locale uses; was the record generated by another locale's provider?")
        return key[len(prefix) :]

    def _format_number(self, value: float, decimals: int | None = None) -> str:
        if decimals is not None:
            text = f"{value:.{decimals}f}"
        else:
            text = str(int(value)) if float(value).is_integer() else str(value)
        return text.replace(".", self.note_language["decimal_separator"])

    def _format_date(self, value: date) -> str:
        language = self.note_language
        layout: str = self.random_element(language["date_formats"])
        return layout.format(
            d=value.day,
            dd=f"{value.day:02d}",
            m=value.month,
            mm=f"{value.month:02d}",
            yyyy=f"{value.year:04d}",
            month=language["month_names"][value.month - 1],
        )

    def _given_name(self, sex: Sex) -> str:
        """A given name for that sex; for `'x'`, from either of Faker's two lists at random."""
        if sex == "x":
            sex = self.random_element(SEXES)
        given: str = self.generator.first_name_female() if sex == "female" else self.generator.first_name_male()
        return given

    @staticmethod
    def _name_fragment(layout: str, role: str, given: str, family: str) -> Fragment:
        return render(layout, {"given": leaf(f"{role}_given_name", given), "family": leaf(f"{role}_family_name", family)})

    def _medication_fragment(self, order: MedicationOrder) -> Fragment:
        """A medication line in this locale's shorthand, marking the drug name."""
        name = leaf("medication", order["medication"])
        if order["dose"] is None or order["unit"] is None or order["route"] is None or order["frequency"] is None:
            return name
        language = self.note_language
        return render(
            language["medication_line"],
            {
                "medication": name,
                "dose": plain(self._format_number(order["dose"])),
                "unit": plain(language["unit_words"][order["unit"]]),
                "route": plain(language["route_shorthand"][self._label_id(order["route"], "route_")]),
                "frequency": plain(language["frequency_shorthand"][self._label_id(order["frequency"], "frequency_")]),
            },
        )

    def _lab_fragment(self, result: LabResult) -> Fragment:
        """A lab result as a note writes it, with the flag only when it is abnormal."""
        analyte = self._label_id(result["analyte"], "")
        if analyte not in self.lab_definitions:
            raise ValueError(f"'{result['analyte']}' is not an analyte label this locale uses; was the record generated by another locale's provider?")
        language = self.note_language
        layout = language["lab_line"] if result["flag"] == self._label("flag_normal") else language["abnormal_lab_line"]
        value = self._format_number(result["value"], self.lab_definitions[analyte]["decimals"])
        if self.lab_definitions[analyte]["unit"] == "ratio":
            # A dimensionless result is written bare in a note ("INR 1.1"), never "INR 1.1 ratio".
            # Every locale's layout writes the unit as " {unit}" after the value; a test holds that.
            layout = layout.replace(" {unit}", "")
        return render(
            layout,
            {"analyte": leaf("lab_analyte", result["analyte"]), "value": leaf("lab_value", value), "unit": plain(result["unit"]), "flag": plain(result["flag"])},
        )

    def _assessment_fragment(self, assessment: AssessmentScore) -> Fragment:
        """The four fields `assessment_score()` returns, and nothing from the instrument."""
        return render(
            self.note_language["assessment_line"],
            {
                "instrument": plain(assessment["instrument"]),
                "score": leaf("assessment_score", str(assessment["score"])),
                "max_score": plain(str(assessment["max_score"])),
                "severity": plain(assessment["severity"]),
            },
        )

    def _check_note_patient(self, patient: Patient, note_date: date) -> None:
        """Refuse a patient the note could not be consistent with."""
        disease = patient["disease"]
        if disease not in self.disease_correlations:
            raise ValueError(f"Disease '{disease}' not found in disease correlations")
        if patient["icd10"] != self.disease_correlations[disease]["icd10"]:
            raise ValueError(f"Patient carries ICD-10 '{patient['icd10']}', but '{disease}' is {self.disease_correlations[disease]['icd10']}")
        self._check_sex_allowed(disease, patient["icd10"], self._sex_id(patient["sex"]))
        if patient["age"] < 0:
            raise ValueError(f"The patient's age must not be negative, got {patient['age']}")
        if _age_on(patient["date_of_birth"], note_date) != patient["age"]:
            raise ValueError(f"The patient is {patient['age']}, but born {patient['date_of_birth']} they are not that age on {note_date}; pass the reference_date the patient was generated against")

    def _note_medication_order(self, patient: Patient) -> MedicationOrder | None:
        """One of the record's own orders, or an order for one of the patient's drugs."""
        if "medication_orders" in patient:
            orders = cast(PatientRecord, patient)["medication_orders"]
            return self.random_element(orders) if orders else None
        interventions = set(self.non_drug_interventions)
        drugs = [medication for medication in patient["medications"] if medication not in interventions]
        if not drugs:
            return None
        medication = self.random_element(drugs)
        return self._medication_order(medication, self.substance_ids.get(medication))

    def _note_lab_result(self, patient: Patient) -> LabResult:
        """One of the record's own results, preferring an abnormal one, or a correlated draw."""
        if "lab_panel" in patient:
            panel = cast(PatientRecord, patient)["lab_panel"]
            if panel:
                normal = self._label("flag_normal")
                abnormal = [result for result in panel if result["flag"] != normal]
                result: LabResult = self.random_element(abnormal or panel)
                return result
        return self.lab_result(disease=patient["disease"])

    def _note_assessment(self, patient: Patient) -> AssessmentScore | None:
        """The record's own assessment; for a bare patient, one if the condition is scored."""
        if "lab_panel" in patient:
            return cast(PatientRecord, patient).get("assessment")
        if _is_scored(patient["icd10"]):
            return self.assessment_score(disease=patient["disease"])
        return None

    def clinical_note(
        self,
        patient: Patient | None = None,
        reference_date: date | None = None,
        *,
        given_name: str | None = None,
        family_name: str | None = None,
        nhs_number: str | None = None,
        record_number: str | int | None = None,
        sex: str | None = None,
        min_words: int | None = None,
    ) -> ClinicalNote:
        """Return a short free-text clinical note and the exact position of everything in it.

        Built for testing de-identification: the note embeds the patient's name, date of
        birth and record number (and in English the NHS Number, from the reserved 999
        range), a relative's name and relationship, the facility, the clinician's name
        and title, an alcohol history, a medication line in clinical shorthand, a lab
        value and the diagnosis, in varied phrasings and date layouts. `spans` marks
        every one of them with its kind, its offsets and whether it is identifying, and
        `text[start:end] == value` holds for every span by construction.

        The note agrees with its patient: the diagnosis, code, symptom, sex, age and date
        of birth are the patient's, the drug is one of the record's own medication orders
        (or, for a bare `patient()`, one of its medications), the lab value is from the
        record's panel or correlated with its condition, and an assessment appears only
        for a condition this package scores. It is signed by a doctor who would see that
        patient (`clinical_notes.note_author_roles()`): a GP or a registrar, the
        consultant of the condition's specialty, a geriatrician for the very old.

        **A child gets a shorter note.** Pass a `patient()` under 18 and the note leaves
        out the lines that quote adult data (`clinical_notes.ADULT_ONLY_NOTE_SLOTS`: the
        alcohol history, the medication line, the lab value, the assessment), is signed by
        a paediatrician or a GP, and refers to the child by name, never as "Mr" or "Mrs".
        Every identifier is still there. With `patient=None` the note is about an adult.

        **Several notes about one patient.** A patient has no name, so the note invents
        one, and a new NHS Number and record number, every time. To write a series of
        notes about the same person, pass their identifiers; each is written exactly as
        given and marked like a generated one.

        **A patient recorded as neither male nor female.** Pass a patient generated with
        `sex='x'`, or `sex='x'` here when the note generates its own record. The note
        refers to them by name in the locale's neutral forms ("Mx Smith" in English,
        "患者张三" in Chinese, never "Mrs" or "Herr"), and the given name is drawn from
        either of Faker's two name lists.

        **A note of a given length.** `min_words` keeps adding lines until the note has at
        least that many words (`clinical_notes.word_count()`; in Chinese each Han character
        is a word): more history from the patient's own symptoms, observations from the
        record's vital signs, the record's other results and medication orders, and plan
        and follow-up lines, each where a reader expects it, repeating phrasings once the
        patient's facts run out. Nothing is lorem ipsum, nothing contradicts the record,
        every added value is marked like the rest, and the lines the note would have had
        without padding come first and unchanged, so a target the note already meets
        returns exactly the note `min_words=None` would.

        Args:
            patient: Optional `patient()` or `patient_record()` from this provider.
                Generated with `patient_record()` if None.
            reference_date: The date the note is written, which is the date the patient's
                `age` must be correct on. Defaults to today; pass the same date you
                generated the patient against if you pinned one.
            given_name: The patient's given name; invented if None.
            family_name: The patient's family name; invented if None.
            nhs_number: The patient's NHS Number, for a locale whose note carries one
                (English); a test-range number if None.
            record_number: The patient's hospital record number; eight random digits
                if None.
            sex: `'male'`, `'female'` or `'x'` (case-insensitive), for the record the
                note generates when `patient` is None; drawn as `patient_record()` draws it
                if None. A patient passed in carries its own sex, so the two together
                raise.
            min_words: Pad the note to at least this many words; None (the default)
                writes the note at its natural length. At most
                `clinical_notes.MAX_NOTE_WORDS`.

        Raises:
            ValueError: If the patient's disease is not in this locale's catalogue, its
                code is not that disease's code, the patient is not their stated age on
                the reference date, a record's labels are not this locale's (a record from
                another locale's provider), an identifier passed in is blank,
                `nhs_number` is passed to a locale whose note has no NHS Number, the
                patient's sex is not a sex ID or contradicts its condition's lock, `sex` is
                passed with a `patient`, or `min_words` is negative or above the cap.
            TypeError: If `min_words` is not an int.
        """
        if min_words is not None:
            if isinstance(min_words, bool) or not isinstance(min_words, int):
                raise TypeError(f"min_words must be an int, got {type(min_words).__name__}")
            if min_words < 0:
                raise ValueError(f"min_words must not be negative, got {min_words}")
            if min_words > MAX_NOTE_WORDS:
                raise ValueError(f"min_words must be at most {MAX_NOTE_WORDS}, got {min_words}")
        note_date = reference_date or date.today()
        if patient is None:
            patient = self.patient_record(reference_date=note_date, sex=sex)
        elif sex is not None:
            raise ValueError("sex= applies only when the note generates its own patient; the patient passed in carries its sex, so generate it with patient(sex=...) or patient_record(sex=...)")
        else:
            self._check_note_patient(patient, note_date)
        identifiers = {"given_name": given_name, "family_name": family_name, "nhs_number": nhs_number, "record_number": record_number}
        for argument, value in identifiers.items():
            if value is not None and not str(value).strip():
                raise ValueError(f"{argument} must not be blank")
        language = self.note_language
        if nhs_number is not None and not any("nhs_number" in template_fields(template) for template in language["templates"]["identity"]):
            raise ValueError("This locale's note carries no NHS Number; the NHS Number is the English note's identifier")

        patient_sex = self._sex_id(patient["sex"])
        adult = patient["age"] >= ADULT_AGE_RANGE[0]
        given = self._given_name(patient_sex) if given_name is None else given_name
        family = self.generator.last_name() if family_name is None else family_name
        kin_id = self._kin_relationship_id(patient["age"])
        kin = KIN_RELATIONSHIPS[kin_id]
        kin_given = self._given_name(kin["sex"])
        kin_family = family if kin["may_share_family_name"] and self.random_int(0, 1) else self.generator.last_name()
        clinician_sex = self._sex_argument(None)
        clinician_given, clinician_family = self._given_name(clinician_sex), self.generator.last_name()
        author_role = self.random_element(note_author_roles(patient["icd10"], patient["age"], ADULT_AGE_RANGE[0]))
        references = language["patient_references"][patient_sex]
        if not adult:
            # A child is not "Mr Smith": keep the references that carry the given name.
            references = tuple(reference for reference in references if "given" in template_fields(reference))

        fragments: dict[str, Fragment] = {
            "facility": leaf("facility", self.healthcare_facility_name()),
            "note_date": leaf("note_date", self._format_date(note_date)),
            "patient_name": self._name_fragment(language["full_name"], "patient", given, family),
            "patient_ref": self._name_fragment(self.random_element(references), "patient", given, family),
            "dob": leaf("date_of_birth", self._format_date(patient["date_of_birth"])),
            "nhs_number": leaf("nhs_number", self.nhs_number() if nhs_number is None else nhs_number),
            "record_number": leaf("record_number", str(self.random_int(*RECORD_NUMBER_RANGE)) if record_number is None else str(record_number)),
            "age": leaf("age", str(patient["age"])),
            "symptom": leaf("symptom", self.random_element(patient["symptoms"])),
            "kin_name": self._name_fragment(language["full_name"], "kin", kin_given, kin_family),
            "kin_relationship": leaf("kin_relationship", self.next_of_kin_relationships[kin_id]),
            "diagnosis": leaf("diagnosis", patient["disease"]),
            "icd10": leaf("icd10", patient["icd10"]),
            "clinician_name": self._name_fragment(language["full_name"], "clinician", clinician_given, clinician_family),
            "job_title": leaf("job_title", self.medical_job_title(role=author_role, sex=clinician_sex)),
        }
        chosen = {"header", "identity", "kin", "presentation", "impression", "signature"}
        order: MedicationOrder | None = None
        lab: LabResult | None = None
        if adult:
            units = self.alcohol_units_per_week()
            order = self._note_medication_order(patient)
            assessment = self._note_assessment(patient)
            fragments.update(self._alcohol_fragments(units))
            lab = self._note_lab_result(patient)
            fragments["lab_line"] = self._lab_fragment(lab)
            chosen |= {"alcohol" if units else "alcohol_none", "lab"}
            if order is not None:
                fragments["medication_line"] = self._medication_fragment(order)
                chosen.add(f"medication_{self._label_id(order['status'], 'medication_status_')}")
            if assessment is not None:
                fragments["assessment_line"] = self._assessment_fragment(assessment)
                chosen.add("assessment")

        templates = language["templates"]
        lines = [(slot, render(self.random_element(templates[slot]), fragments)) for slot in NOTE_SLOTS if slot in chosen]
        if min_words is not None:
            padding = _NotePadding(self, patient, references, given, family, fragments["symptom"].text, order, lab)
            lines = padding.pad(lines, min_words)
        note = join([line for _, line in lines], "\n")
        spans: list[NoteSpan] = [{"kind": cast(NoteSpanKind, kind), "start": start, "end": end, "value": value, "identifying": SPAN_KINDS[kind]} for kind, start, end, value in note.spans]
        return {"text": note.text, "spans": spans, "patient": patient}


class _NotePadding:
    """The extra lines `clinical_note(min_words=...)` adds, drawn from one patient.

    The note is padded section by section, round robin: one line from the history, one
    medication order, one observation or lab result (taking turns), one plan or follow-up
    line (taking turns), then the history again, until the note is long enough. Every
    section first writes what the note has not said yet: the symptoms it has not named,
    the record's other medication orders, its vital signs, the lab results other than the
    one quoted, and each plan and follow-up phrasing once. No line is repeated while any
    section still has a new one. Only then do the sections go round again: symptoms, vital
    signs, the other lab results and the phrasings repeat in turn; an order is written
    once, and the result the note quoted is never quoted again. The phrasings need no
    facts and never run out, which is what makes the loop finite together with the rule
    that every line adds at least one word. Everything is rendered by `render()`, so the
    spans of a padded note are as exact as any other's.
    """

    def __init__(
        self,
        provider: "HealthcareProvider",
        patient: Patient,
        references: tuple[str, ...],
        given: str,
        family: str,
        presented_symptom: str,
        order: MedicationOrder | None,
        lab: LabResult | None,
    ) -> None:
        self.provider = provider
        self.patient = patient
        self.language = provider.note_language
        self.references = references
        self.given = given
        self.family = family
        self.adult = patient["age"] >= ADULT_AGE_RANGE[0]
        symptoms = patient["symptoms"]
        start = symptoms.index(presented_symptom) + 1 if presented_symptom in symptoms else 0
        # The presenting complaint last: it is the one symptom the note has already named.
        self.symptoms = symptoms[start:] + symptoms[:start]
        self.new_symptoms = [symptom for symptom in self.symptoms if symptom != presented_symptom]
        self.order = order
        self.lab = lab
        self.extra_orders: list[MedicationOrder] | None = None
        self.vitals: list[VitalMeasurement] | None = None
        self.results: list[LabResult] | None = None
        self.turns: dict[str, int] = {}
        self.decks: dict[str, list[str]] = {}
        self.rounds: Counter[str] = Counter()

    def pad(self, lines: list[tuple[str, Fragment]], min_words: int) -> list[tuple[str, Fragment]]:
        """Return the note's lines with padding inserted until it has `min_words` words.

        Lines are joined by a newline, which no word crosses, so the count is a sum.

        Raises:
            RuntimeError: If a padding line adds no words, which would otherwise pad forever.
        """
        words = sum(word_count(line.text) for _, line in lines)
        if words >= min_words:
            return lines
        sections = [self._history, self._medication, self._observation_or_result] if self.adult else [self._history]
        sections.append(self._plan_or_follow_up)
        added: dict[str, list[Fragment]] = {"history": [], "medication": [], "observations": [], "results": [], "plan": []}
        new = True
        while words < min_words:
            produced_any = False
            for section in sections:
                produced = section(new)
                if produced is None:
                    continue
                produced_any = True
                place, line = produced
                count = word_count(line.text)
                if count == 0:
                    raise RuntimeError(f"A padding line adds no words, so the note could never reach {min_words}: {line.text!r}")
                added[place].append(line)
                words += count
                if words >= min_words:
                    break
            # A round that found nothing new: every section has used up its new lines.
            new = new and produced_any
        padded: list[tuple[str, Fragment]] = []
        for slot, line in lines:
            if slot == "lab":
                padded.extend(("medication", extra) for extra in added["medication"])
            elif slot == "impression":
                padded.extend(("observations", extra) for extra in added["observations"])
                padded.extend(("results", extra) for extra in added["results"])
            elif slot == "signature":
                padded.extend(("plan", extra) for extra in added["plan"])
            padded.append((slot, line))
            if slot == "presentation":
                padded.extend(("history", extra) for extra in added["history"])
        return padded

    def _take(self, key: str, new: bool, unused: list[Any], again: list[Any]) -> Any | None:
        """The next of `unused`; once they are spent, `again` in turn, unless only new will do."""
        turn = self.turns.get(key, 0)
        self.turns[key] = turn + 1
        if turn < len(unused):
            return unused[turn]
        if new or not again:
            self.turns[key] = turn
            return None
        return again[(turn - len(unused)) % len(again)]

    def _taking_turns(self, key: str, new: bool, sections: list[Any]) -> tuple[str, Fragment] | None:
        """One line from whichever of `sections` has its turn; the next one if it has none."""
        turn = self.turns.get(key, 0)
        for offset in range(len(sections)):
            produced: tuple[str, Fragment] | None = sections[(turn + offset) % len(sections)](new)
            if produced is not None:
                self.turns[key] = turn + offset + 1
                return produced
        return None

    def _template(self, slot: str, new: bool = False) -> str | None:
        """Each of the slot's phrasings once, in a random order, then another round of them."""
        deck = self.decks.setdefault(slot, [])
        if not deck:
            if new and self.rounds[slot]:
                return None
            self.rounds[slot] += 1
            templates = self.language["padding_templates"][slot]
            deck.extend(self.provider.random_sample(templates, length=len(templates)))
        return deck.pop(0)

    def _render(self, template: str, fragments: dict[str, Fragment]) -> Fragment:
        fields = template_fields(template)
        if "patient_ref" in fields:
            fragments["patient_ref"] = self.provider._name_fragment(self.provider.random_element(self.references), "patient", self.given, self.family)
        if "symptom" in fields and "symptom" not in fragments:
            fragments["symptom"] = leaf("symptom", self._next(self.symptoms, "plan_symptom"))
        if "diagnosis" in fields:
            fragments["diagnosis"] = leaf("diagnosis", self.patient["disease"])
        return render(template, fragments)

    def _next(self, pool: list[Any], key: str) -> Any:
        """The pool's elements in order, then again from the start."""
        turn = self.turns.get(key, 0)
        self.turns[key] = turn + 1
        return pool[turn % len(pool)]

    def _history(self, new: bool) -> tuple[str, Fragment] | None:
        """The symptoms the note has not named, then every symptom in turn."""
        symptom = self._take("history", new, self.new_symptoms, self.symptoms)
        if symptom is None:
            return None
        return "history", self._render(cast(str, self._template("history")), {"symptom": leaf("symptom", symptom)})

    def _medication(self, new: bool) -> tuple[str, Fragment] | None:
        """The patient's other medication orders, once each, in their own status's phrasing."""
        provider = self.provider
        if self.extra_orders is None:
            if "medication_orders" in self.patient:
                self.extra_orders = [order for order in cast(PatientRecord, self.patient)["medication_orders"] if order is not self.order]
            else:
                interventions = set(provider.non_drug_interventions)
                written = self.order["medication"] if self.order is not None else None
                drugs = [medication for medication in self.patient["medications"] if medication not in interventions and medication != written]
                self.extra_orders = [provider._medication_order(medication, provider.substance_ids.get(medication)) for medication in drugs]
        order: MedicationOrder | None = self._take("medication", new, self.extra_orders, [])
        if order is None:
            return None
        slot = f"medication_{provider._label_id(order['status'], 'medication_status_')}"
        template: str = provider.random_element(self.language["templates"][slot])
        return "medication", render(template, {"medication_line": provider._medication_fragment(order)})

    def _observation_or_result(self, new: bool) -> tuple[str, Fragment] | None:
        return self._taking_turns("observation_or_result", new, [self._observation, self._result])

    def _observation(self, new: bool) -> tuple[str, Fragment] | None:
        """The record's vital signs; for a bare patient, one correlated set drawn once."""
        provider = self.provider
        if self.vitals is None:
            if "vital_signs" in self.patient:
                self.vitals = list(cast(PatientRecord, self.patient)["vital_signs"])
            else:
                self.vitals = provider.vital_sign_measurements(disease=self.patient["disease"])
        measurement: VitalMeasurement | None = self._take("observation", new, self.vitals, self.vitals)
        if measurement is None:
            return None
        vital = provider._label_id(measurement["name"], "")
        if vital not in provider.vital_definitions:
            raise ValueError(f"'{measurement['name']}' is not a vital-sign label this locale uses; was the record generated by another locale's provider?")
        value = provider._format_number(measurement["value"], provider.vital_definitions[vital]["decimals"])
        unit = plain(self.language["vital_units"][measurement["unit"]])
        line = render(self.language["vital_line"], {"vital": leaf("vital_sign", measurement["name"]), "value": leaf("vital_value", value), "unit": unit})
        return "observations", self._render(cast(str, self._template("observation")), {"vital_line": line})

    def _result(self, new: bool) -> tuple[str, Fragment] | None:
        """The lab results other than the one the note quoted, then those again in turn.

        A bare patient's note drew one correlated result; the rest of its panel is drawn
        once. The quoted test is never written again, neither as a second value nor as a
        repeat of the first, so a panel with nothing else adds no results.
        """
        provider = self.provider
        if self.results is None:
            quoted = self.lab["analyte"] if self.lab is not None else None
            if "lab_panel" in self.patient and cast(PatientRecord, self.patient)["lab_panel"]:
                panel = cast(PatientRecord, self.patient)["lab_panel"]
            else:
                panel = provider.lab_panel(disease=self.patient["disease"])
            self.results = [result for result in panel if result is not self.lab and result["analyte"] != quoted]
        result: LabResult | None = self._take("result", new, self.results, self.results)
        if result is None:
            return None
        template: str = provider.random_element(self.language["templates"]["lab"])
        return "results", render(template, {"lab_line": provider._lab_fragment(result)})

    def _plan_or_follow_up(self, new: bool) -> tuple[str, Fragment] | None:
        return self._taking_turns("plan_or_follow_up", new, [self._plan, self._follow_up])

    def _plan(self, new: bool) -> tuple[str, Fragment] | None:
        template = self._template("plan", new)
        return None if template is None else ("plan", self._render(template, {}))

    def _follow_up(self, new: bool) -> tuple[str, Fragment] | None:
        template = self._template("follow_up", new)
        return None if template is None else ("plan", self._render(template, {}))


def _is_scored(code: str) -> bool:
    """Whether a condition gets an assessment: psychiatric by ICD-10 chapter, or listed.

    Psychiatric conditions are recognised by their chapter rather than by the specialty
    string, which is translated in all six catalogues. Alzheimer's disease is the one
    non-chapter-F condition with an instrument (the MMSE).
    """
    return code.startswith(PSYCHIATRIC_ICD10_CHAPTER) or code in CONDITION_ASSESSMENTS


def _age_on(date_of_birth: date, on: date) -> int:
    """Whole years from `date_of_birth` to `on`, the way an age is stated."""
    return on.year - date_of_birth.year - ((on.month, on.day) < (date_of_birth.month, date_of_birth.day))


def _shift_years(reference_date: date, years: int) -> date:
    """Return the same calendar day `years` years earlier, clamped to a real date.

    29 February minus one year is 28 February; nothing else here needs a calendar.
    """
    year = reference_date.year - years
    day = min(reference_date.day, monthrange(year, reference_date.month)[1])
    return date(year, reference_date.month, day)
