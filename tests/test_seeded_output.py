"""A default call returns what it returned before: seeded output is pinned per locale.

Users pin seeds and compare fixtures, so an opt-in feature (a third sex, a padded note)
must not move a single default draw. `seeded_baseline.json` was captured from release
2.6.0 before either feature existed; see `seeded_baseline.py` for what it records, why
Faker's own names are masked, and when regenerating it is legitimate.
"""

import json

import pytest
from seeded_baseline import BASELINE_PATH, LOCALES, capture, normalise


BASELINE = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))


def test_the_baseline_covers_every_locale() -> None:
    assert set(BASELINE) == set(LOCALES)


@pytest.mark.parametrize("locale", LOCALES)
def test_default_seeded_output_is_unchanged(locale: str) -> None:
    live = normalise(capture(locale))
    for key, expected in BASELINE[locale].items():
        assert live[key] == expected, f"{locale} {key}: a default seeded call no longer returns what it did"
    assert set(live) == set(BASELINE[locale])
