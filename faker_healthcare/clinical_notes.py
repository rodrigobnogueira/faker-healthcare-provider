"""Locale-neutral structure for staff, next of kin, facilities and free-text notes.

The same split as the rest of the package: **structure is locale-neutral, only words are
translated.** This module holds the IDs, the rules and the note skeleton; the words live
in each locale's `constants.py` (job titles, relationships), `note_templates.py` (how a
note is phrased) and the generated `facility_names.py`.

Why a note generator at all
---------------------------
De-identification tools are tested by feeding them free text that contains identifiers
and checking that every identifier comes out and nothing else does. A test like that
needs two things a hand-written note cannot give it: many varied notes, and the exact
position of every identifier in each one. `clinical_note()` returns both: the text, and
a span for every value it embedded, with `text[start:end] == value` guaranteed by
construction rather than by searching the text afterwards (a search finds the patient's
family name inside the next of kin's too, and cannot tell which one it found).

Spans are produced by rendering, never by searching
---------------------------------------------------
Every template is a `str.format`-style string whose fields are placeholders. `render()`
walks the template, appends each literal, and when it reaches a field appends the
fragment for it and records where that fragment's own spans landed. A fragment can carry
spans of its own (a full name carries a given-name span and a family-name span), so the
offsets compose however deeply the templates nest. There is no step that could put a span
in the wrong place, which is why the tests can assert it over thousands of notes.

Padding a note to a length
--------------------------
`clinical_note(min_words=...)` keeps adding lines until the note reaches a word count, for
a test that needs notes of a realistic length. Every added line is clinical and comes
from the same patient: more history (the patient's own symptoms), observations (the
record's vital signs), further results and medication lines (the record's own panel and
orders, through the ordinary `lab` and `medication_*` phrasings), and plan and follow-up
lines. The sections take turns, one line each per round, and each writes what the note
has not said before anything is repeated: no line repeats while any section still has a
new one, and the lab test the note quoted is never quoted again. They go through the
same renderer, so their spans are exact too. The phrasings are `PADDING_SLOTS`, kept apart from `NOTE_SLOTS` because a padding line is repeatable and
a skeleton line is not, and none of them carries gendered agreement with the patient.
`word_count()` is the one definition of a word, in every locale; see its docstring.

What is deliberately NOT here
-----------------------------
- **No instrument items.** An assessment line carries the instrument's name, the score,
  the maximum and the band, the four things `assessment_score()` returns. See
  `assessments.py` for that boundary; a note template is a docstring-sized place to
  break it and must not.
- **No real people or places.** Names come from Faker's person provider, facility names
  from the screened list, addresses from Faker's address provider in a fictional town,
  and the NHS Number from the reserved 999 test range.
"""

import re
from string import Formatter
from typing import NamedTuple

from .types import KinRelationship


__all__ = [
    "ADULT_ONLY_NOTE_SLOTS",
    "DATE_FIELDS",
    "FACILITY_ADDRESS_FIELDS",
    "GENERALIST_ROLE_IDS",
    "GERIATRIC_AGE",
    "IDENTIFYING_SPAN_KINDS",
    "JOB_ROLE_IDS",
    "KIN_RELATIONSHIPS",
    "LINE_FIELDS",
    "MAX_NOTE_WORDS",
    "NAME_FIELDS",
    "NOTE_AUTHOR_ROLE_IDS",
    "NOTE_SLOTS",
    "NOTE_SLOT_FIELDS",
    "OPTIONAL_NOTE_SLOTS",
    "PADDING_SLOTS",
    "PADDING_SLOT_FIELDS",
    "PAEDIATRIC_AUTHOR_ROLE_IDS",
    "RECORD_NUMBER_RANGE",
    "SPAN_KINDS",
    "SPECIALIST_BY_ICD10_CHAPTER",
    "Fragment",
    "join",
    "leaf",
    "note_author_roles",
    "plain",
    "render",
    "template_fields",
    "word_count",
]


# --------------------------------------------------------------------------------------
# Clinical staff
# --------------------------------------------------------------------------------------

# One ID per role. Each locale's MEDICAL_JOB_TITLES maps every ID to the title that role
# carries in that country's health system, as a (female, male, neutral) triple because
# most of the six languages inflect the title for the holder's sex (Oberärztin/Oberarzt,
# Enfermera/Enfermero). The neutral form is what `medical_job_title(sex="x")` returns: the
# language's established gender-neutral title where it has one (Pflegefachperson,
# Stationsleitung, Psiquiatra), otherwise the form that country's health services use
# generically, which is usually the masculine; where the title does not inflect, it is
# that title. Roles were chosen to exist in all six systems: paramedics are left out
# because France and Spain have no equivalent profession.
JOB_ROLE_IDS: tuple[str, ...] = (
    "consultant_psychiatrist",
    "consultant_cardiologist",
    "consultant_neurologist",
    "consultant_general_surgeon",
    "consultant_anaesthetist",
    "consultant_geriatrician",
    "consultant_paediatrician",
    "consultant_emergency_medicine",
    "specialty_registrar",
    "general_practitioner",
    "staff_nurse",
    "ward_manager",
    "clinical_nurse_specialist",
    "mental_health_nurse",
    "midwife",
    "healthcare_assistant",
    "physiotherapist",
    "occupational_therapist",
    "clinical_psychologist",
    "pharmacist",
    "dietitian",
    "speech_and_language_therapist",
    "radiographer",
)

# Who signs a note `clinical_note()` writes. The note ends with a diagnosis and a
# prescribing decision, so it is signed by a doctor, and by one who would see that
# patient: a GP or a doctor in specialty training for anyone, plus the consultant whose
# specialty the condition belongs to, plus a geriatrician from GERIATRIC_AGE. A child is
# seen by a paediatrician or a GP. The condition is matched by its ICD-10 chapter, because
# the specialty strings are translated per locale and the codes are not; a chapter not
# listed here has no consultant among JOB_ROLE_IDS that a reader would expect to sign it.
GENERALIST_ROLE_IDS: tuple[str, ...] = ("general_practitioner", "specialty_registrar")
SPECIALIST_BY_ICD10_CHAPTER: dict[str, str] = {
    "F": "consultant_psychiatrist",
    "G": "consultant_neurologist",
    "I": "consultant_cardiologist",
}
GERIATRIC_AGE = 75
PAEDIATRIC_AUTHOR_ROLE_IDS: tuple[str, ...] = ("consultant_paediatrician", "general_practitioner")

# Every role note_author_roles() can return.
NOTE_AUTHOR_ROLE_IDS: tuple[str, ...] = tuple(
    role for role in JOB_ROLE_IDS if role in {*GENERALIST_ROLE_IDS, *SPECIALIST_BY_ICD10_CHAPTER.values(), "consultant_geriatrician", *PAEDIATRIC_AUTHOR_ROLE_IDS}
)


def note_author_roles(icd10: str, age: int, adult_age: int) -> tuple[str, ...]:
    """The roles that may sign a note about a patient of this age with this condition."""
    if age < adult_age:
        return PAEDIATRIC_AUTHOR_ROLE_IDS
    specialist = SPECIALIST_BY_ICD10_CHAPTER.get(icd10[:1])
    return GENERALIST_ROLE_IDS + ((specialist,) if specialist else ()) + (("consultant_geriatrician",) if age >= GERIATRIC_AGE else ())


# --------------------------------------------------------------------------------------
# Next of kin
# --------------------------------------------------------------------------------------

# Every relationship names its own sex, so a daughter gets a female given name and the
# relationship word never has to be inflected. A relative is always "female" or "male":
# the opt-in third sex `"x"` is for the patient a caller asks about, and a relationship
# word for a relative of neither sex would be a new relationship, not an inflection. The patient-age windows keep the pairing
# plausible; every age from 0 upwards has at least one relationship available, which a
# test asserts.
KIN_RELATIONSHIPS: dict[str, KinRelationship] = {
    "mother": {"sex": "female", "min_patient_age": 0, "max_patient_age": 70, "may_share_family_name": True},
    "father": {"sex": "male", "min_patient_age": 0, "max_patient_age": 70, "may_share_family_name": True},
    "grandmother": {"sex": "female", "min_patient_age": 0, "max_patient_age": 30, "may_share_family_name": True},
    "grandfather": {"sex": "male", "min_patient_age": 0, "max_patient_age": 30, "may_share_family_name": True},
    "wife": {"sex": "female", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": True},
    "husband": {"sex": "male", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": True},
    "female_partner": {"sex": "female", "min_patient_age": 16, "max_patient_age": None, "may_share_family_name": False},
    "male_partner": {"sex": "male", "min_patient_age": 16, "max_patient_age": None, "may_share_family_name": False},
    "daughter": {"sex": "female", "min_patient_age": 40, "max_patient_age": None, "may_share_family_name": True},
    "son": {"sex": "male", "min_patient_age": 40, "max_patient_age": None, "may_share_family_name": True},
    "granddaughter": {"sex": "female", "min_patient_age": 60, "max_patient_age": None, "may_share_family_name": True},
    "grandson": {"sex": "male", "min_patient_age": 60, "max_patient_age": None, "may_share_family_name": True},
    "sister": {"sex": "female", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": True},
    "brother": {"sex": "male", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": True},
    "female_carer": {"sex": "female", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": False},
    "male_carer": {"sex": "male", "min_patient_age": 18, "max_patient_age": None, "may_share_family_name": False},
}


# --------------------------------------------------------------------------------------
# The note skeleton
# --------------------------------------------------------------------------------------

# The lines of a note, in order. A note uses exactly one of `alcohol` / `alcohol_none`
# (by whether the patient drinks) and one of the three medication slots (by the status of
# the order it mentions); the slots in OPTIONAL_NOTE_SLOTS are left out when there is
# nothing to say — no drug for a condition treated only by surgery, no assessment for a
# condition this package does not score.
NOTE_SLOTS: tuple[str, ...] = (
    "header",
    "identity",
    "kin",
    "presentation",
    "alcohol",
    "alcohol_none",
    "medication_current",
    "medication_past",
    "medication_future",
    "lab",
    "assessment",
    "impression",
    "signature",
)

OPTIONAL_NOTE_SLOTS: frozenset[str] = frozenset({"medication_current", "medication_past", "medication_future", "assessment"})

# The slots a note about a child leaves out. Each of them quotes adult data: an alcohol
# history, an adult dose, an adult reference interval, an instrument validated in adults.
# What is left (who, when, where, the relative who came, the complaint, the diagnosis and
# the signature) is every identifier, which is what a de-identification test needs.
ADULT_ONLY_NOTE_SLOTS: frozenset[str] = frozenset({"alcohol", "alcohol_none", "medication_current", "medication_past", "medication_future", "lab", "assessment"})

# Per slot: (placeholders every phrasing must use, placeholders a phrasing may also use).
# `nhs_number` is optional on the identity line because only the English note carries
# one: the NHS Number is the identifier of the health service in England, Wales and the
# Isle of Man, and a Spanish or Chinese record would not hold it. Every locale carries a
# hospital `record_number` instead, which a local record always has.
NOTE_SLOT_FIELDS: dict[str, tuple[frozenset[str], frozenset[str]]] = {
    "header": (frozenset({"facility", "note_date"}), frozenset()),
    "identity": (frozenset({"patient_name", "dob", "record_number"}), frozenset({"nhs_number"})),
    "kin": (frozenset({"kin_name", "kin_relationship"}), frozenset()),
    "presentation": (frozenset({"age", "symptom"}), frozenset({"patient_ref"})),
    "alcohol": (frozenset({"alcohol_category"}), frozenset({"alcohol_units", "alcohol_grams"})),
    "alcohol_none": (frozenset({"alcohol_category"}), frozenset({"alcohol_units", "alcohol_grams"})),
    "medication_current": (frozenset({"medication_line"}), frozenset()),
    "medication_past": (frozenset({"medication_line"}), frozenset()),
    "medication_future": (frozenset({"medication_line"}), frozenset()),
    "lab": (frozenset({"lab_line"}), frozenset()),
    "assessment": (frozenset({"assessment_line"}), frozenset()),
    "impression": (frozenset({"diagnosis", "icd10"}), frozenset()),
    "signature": (frozenset({"clinician_name", "job_title"}), frozenset()),
}

# The fields of the composite values, which each locale lays out in its NoteLanguage.
# Each tuple is the exact set a layout must use.
NAME_FIELDS: frozenset[str] = frozenset({"given", "family"})
LINE_FIELDS: dict[str, frozenset[str]] = {
    "medication_line": frozenset({"medication", "dose", "unit", "route", "frequency"}),
    "lab_line": frozenset({"analyte", "value", "unit"}),
    "abnormal_lab_line": frozenset({"analyte", "value", "unit", "flag"}),
    "assessment_line": frozenset({"instrument", "score", "max_score", "severity"}),
    "vital_line": frozenset({"vital", "value", "unit"}),
}
FACILITY_ADDRESS_FIELDS: frozenset[str] = frozenset({"street_address", "postcode", "place"})

# The extra lines `clinical_note(min_words=...)` adds, which repeat only once every new line
# is used. Each is placed in the skeleton where a reader expects it: `history` after the
# presentation, `observation` and then further lab results (phrased by the `lab` slot)
# before the impression, `plan` and `follow_up` before the signature; the record's other
# medication orders go before the lab line, phrased by their own `medication_*` slot. A child's note pads with `history`,
# `plan` and `follow_up` only, because the rest quotes adult data. Every phrasing must
# carry words of its own (a test holds that), which is what guarantees padding ends.
PADDING_SLOTS: tuple[str, ...] = ("history", "observation", "plan", "follow_up")
PADDING_SLOT_FIELDS: dict[str, tuple[frozenset[str], frozenset[str]]] = {
    "history": (frozenset({"symptom"}), frozenset({"patient_ref"})),
    "observation": (frozenset({"vital_line"}), frozenset()),
    "plan": (frozenset(), frozenset({"diagnosis", "symptom", "patient_ref"})),
    "follow_up": (frozenset(), frozenset()),
}

# The largest `min_words` a note accepts. Padding is linear in the target, so this is a
# guard against a typo of a few extra zeros, not a performance limit: a long discharge
# summary is a few thousand words.
MAX_NOTE_WORDS = 50_000
DATE_FIELDS: frozenset[str] = frozenset({"d", "dd", "m", "mm", "yyyy", "month"})

# A hospital record number: eight digits, never starting with 0 so it reads the same
# whether or not a system strips leading zeros. It is issued by the fictional facility
# the note comes from, so unlike the NHS Number there is no authority and no live range
# for it to collide with.
RECORD_NUMBER_RANGE: tuple[int, int] = (10_000_000, 99_999_999)


# --------------------------------------------------------------------------------------
# Span kinds
# --------------------------------------------------------------------------------------

# Every kind a note can mark, and whether a de-identification tool is expected to
# remove it. Conservative on purpose: the facility and the date of the note are marked
# identifying because together with the rest they narrow a record down to a person. Age
# is not, because a de-identification rule that treats it as identifying (HIPAA Safe
# Harbor does above 89) is a policy for the caller to apply, not a fact about the text.
SPAN_KINDS: dict[str, bool] = {
    "patient_given_name": True,
    "patient_family_name": True,
    "date_of_birth": True,
    "nhs_number": True,
    "record_number": True,
    "kin_given_name": True,
    "kin_family_name": True,
    "clinician_given_name": True,
    "clinician_family_name": True,
    "facility": True,
    "note_date": True,
    "age": False,
    "symptom": False,
    "kin_relationship": False,
    "alcohol_units": False,
    "alcohol_grams": False,
    "alcohol_category": False,
    "medication": False,
    "lab_analyte": False,
    "lab_value": False,
    "vital_sign": False,
    "vital_value": False,
    "assessment_score": False,
    "diagnosis": False,
    "icd10": False,
    "job_title": False,
}

IDENTIFYING_SPAN_KINDS: frozenset[str] = frozenset(kind for kind, identifying in SPAN_KINDS.items() if identifying)


# --------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------


class Fragment(NamedTuple):
    """A piece of note text and the spans inside it, as (kind, start, end, value).

    Offsets are relative to the start of `text`; `render()` and `join()` shift them when
    a fragment is placed inside a larger one.
    """

    text: str
    spans: tuple[tuple[str, int, int, str], ...] = ()


def plain(text: str) -> Fragment:
    """A fragment that marks nothing: a unit, a route abbreviation, punctuation."""
    return Fragment(text)


def leaf(kind: str, value: str) -> Fragment:
    """A fragment that is entirely one marked value."""
    if kind not in SPAN_KINDS:
        raise ValueError(f"Unknown span kind '{kind}'")
    return Fragment(value, ((kind, 0, len(value), value),))


def template_fields(template: str) -> set[str]:
    """The placeholder names a template uses, in `str.format` syntax."""
    return {field for _, field, _, _ in Formatter().parse(template) if field is not None}


def render(template: str, fragments: dict[str, Fragment]) -> Fragment:
    """Fill a template with fragments, carrying every fragment's spans along.

    Raises:
        ValueError: If the template uses a placeholder with no fragment, or a format
            spec or conversion — templates are plain `{name}` fields, and a `{dose:.1f}`
            would change the text without changing the span.
    """
    text: list[str] = []
    spans: list[tuple[str, int, int, str]] = []
    length = 0
    for literal, field, spec, conversion in Formatter().parse(template):
        text.append(literal)
        length += len(literal)
        if field is None:
            continue
        if spec or conversion:
            raise ValueError(f"Template field '{field}' carries a format spec or conversion: {template!r}")
        if field not in fragments:
            raise ValueError(f"Template uses '{{{field}}}', which has no value: {template!r}")
        fragment = fragments[field]
        spans.extend((kind, start + length, end + length, value) for kind, start, end, value in fragment.spans)
        text.append(fragment.text)
        length += len(fragment.text)
    return Fragment("".join(text), tuple(spans))


def join(fragments: list[Fragment], separator: str) -> Fragment:
    """Concatenate fragments with a separator, shifting each one's spans into place."""
    text: list[str] = []
    spans: list[tuple[str, int, int, str]] = []
    length = 0
    for index, fragment in enumerate(fragments):
        if index:
            text.append(separator)
            length += len(separator)
        spans.extend((kind, start + length, end + length, value) for kind, start, end, value in fragment.spans)
        text.append(fragment.text)
        length += len(fragment.text)
    return Fragment("".join(text), tuple(spans))


# Han ideographs: the CJK Unified Ideographs block, Extension A, and the compatibility block.
_HAN = "\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
_WORD_TOKEN = re.compile(rf"[{_HAN}]|[^\s{_HAN}]+")


def word_count(text: str) -> int:
    """Count the words in a note the way `clinical_note(min_words=...)` does.

    A word is a run of characters between whitespace that contains at least one letter or
    digit, so "6.7", "mmol/L." and "1-0-1" are one word each and a lone "-" or ":" is
    none. Chinese is written without spaces, so there **each Han character counts as one
    word** — the unit Chinese word counts conventionally use (字数) — and the Latin,
    numeric and punctuation runs between them follow the rule above: "血钾 3.5 mmol/L。"
    is two characters plus two words, four. One definition for all six locales; a note in
    a Latin-script language has no Han characters and so only the first rule applies.
    """
    return sum(1 for token in _WORD_TOKEN.findall(text) if any(character.isalnum() for character in token))
