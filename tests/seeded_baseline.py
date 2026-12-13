"""Capture what a fixed seed produces, so a change can prove it did not move a default draw.

`tests/test_seeded_output.py` compares the live provider against `seeded_baseline.json`,
which this module writes. The JSON was captured from release 2.6.0 (`b4e958a`) before
the opt-in third sex and note padding were added, and both features had to leave it
byte-identical: users pin seeds, and a default call must keep returning what it returned.

Only the provider's own draws are recorded. The names and addresses Faker's own providers
supply are stubbed with fixed values that draw nothing, because their lists change between
Faker releases: a list of another length consumes a different number of random bits, which
would shift every draw after it. Each section also starts from its own seeded instance, so
one section's draws cannot move another's.

Regenerate it only for a change that is meant to move seeded output (a new condition
does), and say so in the PR:

    python tests/seeded_baseline.py
"""

import importlib
import json
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

from faker import Faker

from faker_healthcare import HealthcareProvider


BASELINE_PATH = Path(__file__).resolve().parent / "seeded_baseline.json"
LOCALES = ("en_US", "pt_BR", "es_ES", "zh_CN", "fr_FR", "de_DE")
SEED = 2026
REFERENCE_DATE = date(2026, 6, 15)
FAKER_STUBS = {
    "first_name_female": "Ann",
    "first_name_male": "Bob",
    "last_name": "Doe",
    "street_address": "1 Test Street",
    "postcode": "TE5 7ST",
}


def _fake(locale: str) -> Faker:
    fake = Faker(locale)
    provider = HealthcareProvider if locale == "en_US" else importlib.import_module(f"faker_healthcare.{locale}").Provider
    fake.add_provider(provider)
    for generator in fake.factories:
        for method, value in FAKER_STUBS.items():
            setattr(generator, method, lambda value=value: value)
    fake.seed_instance(SEED)
    return fake


SECTIONS: dict[str, Callable[[Faker], Any]] = {
    "patients": lambda fake: [fake.patient(reference_date=REFERENCE_DATE) for _ in range(4)],
    "record": lambda fake: fake.patient_record(reference_date=REFERENCE_DATE),
    "body_measurements": lambda fake: [fake.body_measurements(), fake.body_measurements(sex="female", age=54)],
    "job_titles": lambda fake: [
        fake.medical_job_title(),
        fake.medical_job_title(role="staff_nurse"),
        fake.medical_job_title(role="consultant_cardiologist", sex="female"),
    ],
    "kin": lambda fake: [fake.next_of_kin_relationship(), fake.next_of_kin_relationship(patient_age=80)],
    "notes": lambda fake: [fake.clinical_note(reference_date=REFERENCE_DATE) for _ in range(2)],
    "note_about_a_patient": lambda fake: fake.clinical_note(patient=fake.patient(reference_date=REFERENCE_DATE), reference_date=REFERENCE_DATE),
    "tail": lambda fake: [fake.disease(), fake.alcohol_units_per_week(), fake.nhs_number()],
}


def capture(locale: str) -> dict[str, Any]:
    """Each section's default calls, from a freshly seeded instance."""
    return {name: section(_fake(locale)) for name, section in SECTIONS.items()}


def normalise(value: Any) -> Any:
    """JSON round trip: dates become ISO strings, tuples become lists."""
    return json.loads(json.dumps(value, default=str, ensure_ascii=False))


if __name__ == "__main__":
    BASELINE_PATH.write_text(
        json.dumps({locale: normalise(capture(locale)) for locale in LOCALES}, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
        encoding="utf-8",
    )
