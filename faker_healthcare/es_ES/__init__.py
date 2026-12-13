from collections.abc import Mapping

from faker.providers import ElementsType

from .. import HealthcareProvider as BaseHealthcareProvider
from ..types import DiseaseData, NoteLanguage
from .clinical_labels import CLINICAL_LABELS, MEDICATION_NAMES
from .constants import (
    ALLERGIES,
    BLOOD_TYPES,
    HOSPITAL_DEPARTMENTS,
    INSURANCE_PLANS,
    MEDICAL_JOB_TITLES,
    MEDICAL_PROCEDURES,
    NEXT_OF_KIN_RELATIONSHIPS,
    NON_DRUG_INTERVENTIONS,
    VITAL_SIGNS,
)
from .facility_names import FACILITIES
from .note_templates import NOTE_LANGUAGE


class Provider(BaseHealthcareProvider):
    """Proveedor de Faker para generar datos médicos/sanitarios falsos (es_ES)."""

    def _load_disease_correlations(self) -> dict[str, DiseaseData]:
        from .disease_correlations import DISEASE_CORRELATIONS

        return DISEASE_CORRELATIONS

    hospital_departments: ElementsType[str] = HOSPITAL_DEPARTMENTS
    blood_types: ElementsType[str] = BLOOD_TYPES
    allergies: ElementsType[str] = ALLERGIES
    medical_procedures: ElementsType[str] = MEDICAL_PROCEDURES
    insurance_plans: ElementsType[str] = INSURANCE_PLANS
    vital_signs: ElementsType[str] = VITAL_SIGNS
    non_drug_interventions: ElementsType[str] = NON_DRUG_INTERVENTIONS

    # Words only. The units, reference intervals, dose ladders and assessment ranges
    # behind the measurement, prescribing and assessment APIs are locale-neutral and stay
    # in faker_healthcare/clinical_values.py, prescribing.py and assessments.py.
    clinical_labels: Mapping[str, str] = CLINICAL_LABELS
    medication_names: Mapping[str, str] = MEDICATION_NAMES

    # Words for staff, next of kin and notes; the role and relationship IDs, the note
    # skeleton and the span kinds are locale-neutral, in faker_healthcare/clinical_notes.py.
    medical_job_titles: Mapping[str, tuple[str, str, str]] = MEDICAL_JOB_TITLES
    next_of_kin_relationships: Mapping[str, str] = NEXT_OF_KIN_RELATIONSHIPS
    healthcare_facilities: tuple[tuple[str, str], ...] = FACILITIES
    note_language: NoteLanguage = NOTE_LANGUAGE
