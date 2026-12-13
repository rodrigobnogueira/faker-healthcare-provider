"""Shared type definitions for the healthcare provider.

A note on optional keys. Two of the shapes below have keys that are present only
sometimes — a demographic constraint may pin sex, an age range, or both, and a patient
record carries an assessment score only for a psychiatric condition. `typing.NotRequired`
expresses that in one class, but it arrived in Python 3.11 and these shapes were written
for a 3.10 floor, so the two-class form is used instead: a `TypedDict` holding the
required keys, and a subclass declared `total=False` adding the optional ones. The floor
is now 3.11 (`requires-python = ">=3.11"` in pyproject.toml), so `NotRequired` is
available; switching to it is a refactor of its own, not part of a floor bump.
"""

from datetime import date
from typing import Literal, TypedDict


# The direction a condition pushes an analyte or a vital sign in, and the flag a
# generated value carries. Both are locale-neutral IDs, never display text: the words a
# consumer sees come from that locale's CLINICAL_LABELS (`flag_low` / `flag_normal` /
# `flag_high`).
Direction = Literal["low", "high"]
Flag = Literal["low", "normal", "high"]

# The two anthropometric reference classes this package models: the keys of BODY_PROFILES,
# the only values a DEMOGRAPHIC_CONSTRAINTS lock can name, the sex of a next-of-kin
# relationship, and the only values a default draw produces.
BinarySex = Literal["male", "female"]

# The values `patient()` can return in its `sex` field: the two above plus `"x"`, a patient
# recorded as neither male nor female (as some health records and identity documents
# allow). `"x"` is opt-in only: a caller passes `sex="x"`, and no default draw returns it,
# so seeded output is the same as before it existed. Locale-neutral IDs, like every other
# ID here, not display text.
Sex = Literal["male", "female", "x"]


class DiseaseData(TypedDict):
    """Structure for disease correlation data.

    Demographic constraints (a female-only or paediatric condition) are deliberately NOT
    here: sex and age are the same facts in all six languages, so they live once in
    `clinical_values.DEMOGRAPHIC_CONSTRAINTS`, keyed by ICD-10 code, rather than being
    copied into six catalogues that could then disagree.
    """

    icd10: str
    symptoms: list[str]
    medications: list[str]
    medical_specialty: str


class DemographicConstraint(TypedDict, total=False):
    """Who a condition can occur in, in `faker_healthcare.clinical_values`.

    Every key is optional and an entry states only what it actually knows: preeclampsia
    pins `sex` and both age bounds, prostate cancer pins `sex` and a floor, bronchiolitis
    pins only a ceiling. An absent key is "no constraint", never a default.

    Sex comes in two strengths, because most conditions are neither locked to one sex nor
    evenly split between them:

    - `sex` is an **absolute** lock. Preeclampsia is female, full stop.
    - `female_probability` is a **weighting** — the share of patients who are female, a
      float strictly between 0 and 1. Breast cancer is 99% female, not 100%: male breast
      cancer is under 1% of cases and a package that could not generate one would be
      wrong in the other direction. The two keys are mutually exclusive; a weight of 0 or
      1 is a lock and must be written as one.

    Age comes in the same two strengths:

    - `min_age` / `max_age` are inclusive bounds on a plausible patient's age, not on the
      age at diagnosis and not a hard clinical limit. Inside them the draw is uniform.
    - `age_bands` replaces them with a **shape**: a tuple of `(share, lowest, highest)`
      triples, where `share` is the percentage of patients in that band and the draw is
      uniform within it. The bands are contiguous, ascending, and their shares sum to
      100, so the first band's floor and the last band's ceiling are the age bounds —
      which is why `age_bands` is mutually exclusive with `min_age` / `max_age` rather
      than restating them. A condition whose real population is nothing like uniform
      (two-thirds of people living with congenital heart disease are adults) gets a
      band; a condition whose shape nobody here can source keeps the uniform draw.
    """

    sex: BinarySex
    female_probability: float
    min_age: int
    max_age: int
    age_bands: tuple[tuple[int, int, int], ...]


class PatientScenario(TypedDict):
    """Structure for patient scenario data."""

    disease: str
    icd10: str
    symptoms: list[str]
    medications: list[str]
    medical_specialty: str


class Patient(PatientScenario):
    """A scenario plus demographics that satisfy that condition's constraints.

    `sex` is a locale-neutral ID (`'male'` / `'female'`, or `'x'` when the caller asked
    for it), not a display word, because it is also the argument
    `body_measurements(sex=...)` takes. `date_of_birth` is
    consistent with `age` on the reference date the patient was generated against.
    """

    sex: Sex
    age: int
    date_of_birth: date


class VitalDefinition(TypedDict):
    """Numeric definition of one vital sign, in `faker_healthcare.clinical_values`.

    `low`/`high` are the adult reference range (an in-range value is drawn between
    them); `min_value`/`max_value` are the outermost values the generator will ever
    produce for this sign, so a condition that pushes it out of range still lands on a
    number seen in practice. Locale-neutral: only the display name is translated.
    """

    unit: str
    low: float
    high: float
    decimals: int
    min_value: float
    max_value: float


class LabDefinition(TypedDict):
    """Numeric definition of one laboratory analyte, in `faker_healthcare.clinical_values`.

    Same contract as `VitalDefinition`, with the reference interval named the way a
    report names it. Units are SI throughout — see the module docstring of
    `clinical_values.py`.
    """

    unit: str
    ref_low: float
    ref_high: float
    decimals: int
    min_value: float
    max_value: float


class VitalMeasurement(TypedDict):
    """One measured vital sign: a localized name, a number, and its unit."""

    name: str
    value: float
    unit: str


class BloodPressure(TypedDict):
    """A blood-pressure reading. `systolic` is always greater than `diastolic`."""

    systolic: int
    diastolic: int
    unit: str


class LabResult(TypedDict):
    """One laboratory result, with the reference interval it is flagged against.

    `analyte` and `flag` are localized display strings; `flag` always agrees with
    `value` compared to `reference_low`/`reference_high`.
    """

    analyte: str
    value: float
    unit: str
    reference_low: float
    reference_high: float
    flag: str


class BodyMeasurements(TypedDict):
    """Height, weight, and the BMI computed from them (never drawn independently)."""

    height_cm: float
    weight_kg: float
    bmi: float


class DoseLadder(TypedDict):
    """The dispensed strengths of one substance, in `faker_healthcare.prescribing`.

    `route` and `frequencies` belong to the substance rather than to the order: insulin
    is subcutaneous whatever it is prescribed for, and methotrexate is weekly. Both are
    locale-neutral IDs whose display words live in each locale's CLINICAL_LABELS.
    """

    unit: str
    doses: tuple[float, ...]
    route: str
    frequencies: tuple[str, ...]


class MedicationOrder(TypedDict):
    """One prescribed medication: what, how much, how, how often, and when.

    `medication`, `route`, `frequency` and `status` are localized display strings; `unit`
    is an international abbreviation and is not translated, like the laboratory units.

    `dose` and `unit` are `None` — and `route` and `frequency` with them — for a
    substance this package has no verified adult dose ladder for (a drug class such as
    "Antibiotics", or a cytotoxic dosed by body surface area). The order still names the
    medication and its status; it does not invent a milligram figure. See
    `faker_healthcare/prescribing.py`.
    """

    medication: str
    dose: float | None
    unit: str | None
    route: str | None
    frequency: str | None
    status: str


class AssessmentScore(TypedDict):
    """One clinical assessment result: the instrument, the number, and the band.

    Deliberately nothing else. See the module docstring of
    `faker_healthcare/assessments.py` for why the items of an instrument are never
    reproduced here.
    """

    instrument: str
    score: int
    max_score: int
    severity: str


class AssessmentInstrument(TypedDict):
    """The scored range of one instrument, in `faker_healthcare.assessments`."""

    name: str
    max_score: int
    higher_is_worse: bool
    bands: tuple[tuple[int, str], ...]
    significant_from: int


class _PatientRecordBase(Patient):
    """The keys every patient record carries (see PatientRecord)."""

    vital_signs: list[VitalMeasurement]
    lab_panel: list[LabResult]
    medication_orders: list[MedicationOrder]


class PatientRecord(_PatientRecordBase, total=False):
    """A complete correlated record: demographics, scenario, measurements, medications.

    `assessment` is the one optional key — it is present only for a psychiatric
    condition, because a PHQ-9 score on a record whose diagnosis is a fractured wrist is
    not a realistic record. Two classes rather than one `NotRequired`, for the reason
    given in this module's docstring.
    """

    assessment: AssessmentScore


class KinRelationship(TypedDict):
    """Who a next-of-kin relationship can be, in `faker_healthcare.clinical_notes`.

    `sex` is the relative's sex, which is what picks a matching given name. The age
    window is the *patient's* age, inclusive: a patient of 85 is not brought to clinic by
    their mother, and a patient of 20 has no adult grandchild. `max_patient_age` is
    `None` for no upper bound. `may_share_family_name` is false for the relationships that
    are not family (a carer); for the rest the family name is shared on a coin toss,
    because naming conventions differ by country and by family.
    """

    sex: BinarySex
    min_patient_age: int
    max_patient_age: int | None
    may_share_family_name: bool


class HealthcareFacility(TypedDict):
    """A fictional facility and its postal address.

    `name` comes from a screened, committed list (see `scripts/generate_facility_names.py`)
    and `address` is a street address and postcode from Faker's own address provider for
    the generator's locale, placed in the facility's fictional town, so the town in the
    name and the town in the address agree.
    """

    name: str
    address: str


# Everything `clinical_note()` marks in its text. The identifying kinds are listed in
# `faker_healthcare.clinical_notes.IDENTIFYING_SPAN_KINDS`; a test asserts that this
# Literal and the module's kind table are the same set.
NoteSpanKind = Literal[
    "patient_given_name",
    "patient_family_name",
    "date_of_birth",
    "nhs_number",
    "record_number",
    "kin_given_name",
    "kin_family_name",
    "clinician_given_name",
    "clinician_family_name",
    "facility",
    "note_date",
    "age",
    "symptom",
    "kin_relationship",
    "alcohol_units",
    "alcohol_grams",
    "alcohol_category",
    "medication",
    "lab_analyte",
    "lab_value",
    "vital_sign",
    "vital_value",
    "assessment_score",
    "diagnosis",
    "icd10",
    "job_title",
]


class NoteSpan(TypedDict):
    """One marked value inside a generated note: `text[start:end] == value`, always.

    `identifying` says whether a de-identification tool is expected to remove it: names,
    dates, identifiers, the facility. The clinical content (a drug name, a lab value, a
    diagnosis) is marked too, with `identifying` false, so a test can also assert that a
    scrubber left it alone.
    """

    kind: NoteSpanKind
    start: int
    end: int
    value: str
    identifying: bool


class ClinicalNote(TypedDict):
    """A short free-text note, the ground truth of what it embeds, and its patient.

    `patient` is the patient or record the note was written about — the one passed in, or
    the record generated for it — so the structured data and the free text can be checked
    against each other.
    """

    text: str
    spans: list[NoteSpan]
    patient: Patient


class NoteLanguage(TypedDict):
    """How one locale writes a clinical note: the words, never the structure.

    The slots, their order, the placeholders each slot may use and which of them are
    identifying live once in `faker_healthcare.clinical_notes`; this carries only what
    differs by language. Every locale defines every key, and every template is checked
    against the placeholders its slot allows (`tests/test_notes.py`).

    - `templates`: slot ID -> the phrasings of that line, at least two.
    - `full_name`: how a full name is written (`"{given} {family}"`, `"{family}{given}"`).
    - `patient_references`: per sex ID (`female`, `male`, `x`), the ways a note opens a
      sentence about the patient (`"Mrs {family}"`, `"Frau {family}"`, `"{family}女士"`).
      No template refers to the patient by pronoun, so these are the only words that vary
      with the patient's sex; the `x` forms carry no gendered honorific.
    - `month_names`: twelve month names, January first, for the dates that spell one out.
    - `date_formats`: date layouts over the fields `d`, `dd`, `m`, `mm`, `yyyy`, `month`.
    - `decimal_separator`: `"."` or `","`.
    - `route_shorthand`, `frequency_shorthand`: route and frequency ID -> how a clinician
      in that country abbreviates it on a medication line (`BD`, `1-0-1`, `bid`).
    - `unit_words`: dose unit -> how it is written on a medication line.
    - `medication_line`, `lab_line`, `abnormal_lab_line`, `assessment_line`, `vital_line`:
      the layout of those composite values.
    - `vital_units`: vital-sign unit (as `vital_sign_measurement()` returns it) -> how this
      locale's notes write it after the value (`irpm`, `lpm`, `Atemzüge/min`, `次/分`).
    - `padding_templates`: padding slot ID -> the phrasings of the extra lines
      `clinical_note(min_words=...)` adds (`clinical_notes.PADDING_SLOTS`), at least three.
    - `facility_address`: the postal-address layout over `street_address`, `postcode`
      and `place`.
    """

    templates: dict[str, tuple[str, ...]]
    full_name: str
    patient_references: dict[str, tuple[str, ...]]
    month_names: tuple[str, ...]
    date_formats: tuple[str, ...]
    decimal_separator: str
    route_shorthand: dict[str, str]
    frequency_shorthand: dict[str, str]
    unit_words: dict[str, str]
    medication_line: str
    lab_line: str
    abnormal_lab_line: str
    assessment_line: str
    vital_line: str
    vital_units: dict[str, str]
    facility_address: str
    padding_templates: dict[str, tuple[str, ...]]
