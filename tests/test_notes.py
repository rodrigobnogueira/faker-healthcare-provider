"""Tests for clinical staff, next of kin, facilities and free-text clinical notes.

The note generator exists for de-identification testing, so its one promise that
matters most is that the ground truth is exact: every span's `text[start:end]` is its
`value`, over thousands of seeded notes in every locale, and the note agrees with the
patient it was written about. The rest is the usual parity: every locale defines every
role, relationship, slot and shorthand key, and no template uses a placeholder its slot
does not allow.
"""

import importlib
import re
import typing
from collections import Counter
from datetime import date
from pathlib import Path
from string import Formatter
from types import ModuleType
from typing import Any

import pytest
from conftest import load_facility_name_generator
from faker import Faker

from faker_healthcare import HealthcareProvider
from faker_healthcare.clinical_notes import (
    ADULT_ONLY_NOTE_SLOTS,
    DATE_FIELDS,
    FACILITY_ADDRESS_FIELDS,
    IDENTIFYING_SPAN_KINDS,
    JOB_ROLE_IDS,
    KIN_RELATIONSHIPS,
    LINE_FIELDS,
    NAME_FIELDS,
    NOTE_AUTHOR_ROLE_IDS,
    NOTE_SLOT_FIELDS,
    NOTE_SLOTS,
    OPTIONAL_NOTE_SLOTS,
    RECORD_NUMBER_RANGE,
    SPAN_KINDS,
    Fragment,
    join,
    leaf,
    note_author_roles,
    plain,
    render,
    template_fields,
)
from faker_healthcare.clinical_values import ADULT_AGE_RANGE, ALCOHOL_UNIT_GRAMS, PATIENT_AGE_RANGE
from faker_healthcare.identifiers import NHS_TEST_RANGE_PREFIX, nhs_number_is_valid
from faker_healthcare.prescribing import DOSE_LADDERS, FREQUENCY_IDS, ROUTE_IDS
from faker_healthcare.types import NoteSpanKind


SUPPORTED_LOCALES = ["en_US", "pt_BR", "es_ES", "zh_CN", "fr_FR", "de_DE"]
NON_ENGLISH_LOCALES = [locale for locale in SUPPORTED_LOCALES if locale != "en_US"]
JAPANESE_KANA_RE = re.compile(r"[぀-ヿ]")
REFERENCE_DATE = date(2026, 6, 15)

# Enough draws that every slot variant, every relationship and both alcohol branches are
# reached many times over, while keeping the module to a few seconds.
DRAWS_PER_LOCALE = 400

_facility_generator = load_facility_name_generator()


def _package(locale: str) -> str:
    return "faker_healthcare" if locale == "en_US" else f"faker_healthcare.{locale}"


def _module(locale: str, name: str) -> ModuleType:
    return importlib.import_module(f"{_package(locale)}.{name}")


def _provider_class(locale: str) -> type[HealthcareProvider]:
    if locale == "en_US":
        return HealthcareProvider
    provider: type[HealthcareProvider] = importlib.import_module(_package(locale)).Provider
    return provider


def _fake(locale: str, seed: int | None = None) -> Faker:
    fake = Faker(locale)
    fake.add_provider(_provider_class(locale))
    if seed is not None:
        fake.seed_instance(seed)
    return fake


def _provider(fake: Faker) -> HealthcareProvider:
    return next(p for p in fake.providers if isinstance(p, HealthcareProvider))


def _language(locale: str) -> dict[str, Any]:
    language: dict[str, Any] = _module(locale, "note_templates").NOTE_LANGUAGE
    return language


def _job_titles(locale: str) -> dict[str, tuple[str, str]]:
    titles: dict[str, tuple[str, str]] = _module(locale, "constants").MEDICAL_JOB_TITLES
    return titles


def _relationships(locale: str) -> dict[str, str]:
    words: dict[str, str] = _module(locale, "constants").NEXT_OF_KIN_RELATIONSHIPS
    return words


def _facilities(locale: str) -> tuple[tuple[str, str], ...]:
    facilities: tuple[tuple[str, str], ...] = _module(locale, "facility_names").FACILITIES
    return facilities


def _script_locale(locale: str) -> str:
    return "en" if locale == "en_US" else locale


def _date_renderings(locale: str, value: date) -> set[str]:
    language = _language(locale)
    return {
        layout.format(d=value.day, dd=f"{value.day:02d}", m=value.month, mm=f"{value.month:02d}", yyyy=f"{value.year:04d}", month=language["month_names"][value.month - 1])
        for layout in language["date_formats"]
    }


def _values(note: dict[str, Any], kind: str) -> list[str]:
    return [span["value"] for span in note["spans"] if span["kind"] == kind]


# --------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------


class TestRendering:
    def test_render_places_every_span_where_its_value_is(self) -> None:
        name = render("{given} {family}", {"given": leaf("patient_given_name", "Ann"), "family": leaf("patient_family_name", "Lee")})
        line = render("Re: {name}, DOB {dob}.", {"name": name, "dob": leaf("date_of_birth", "01/02/1960")})
        assert line.text == "Re: Ann Lee, DOB 01/02/1960."
        assert [line.text[start:end] for _, start, end, _ in line.spans] == ["Ann", "Lee", "01/02/1960"]
        assert [value for *_, value in line.spans] == ["Ann", "Lee", "01/02/1960"]

    def test_join_shifts_later_fragments_by_the_separator(self) -> None:
        joined = join([Fragment("ab"), leaf("icd10", "I10"), render("x{v}", {"v": leaf("age", "54")})], "\n")
        assert joined.text == "ab\nI10\nx54"
        assert [joined.text[start:end] for _, start, end, _ in joined.spans] == ["I10", "54"]

    def test_a_plain_fragment_marks_nothing(self) -> None:
        assert render("{unit}", {"unit": plain("mg")}).spans == ()

    def test_an_unknown_placeholder_raises(self) -> None:
        with pytest.raises(ValueError, match="no value"):
            render("{missing}", {})

    def test_a_format_spec_raises(self) -> None:
        """`{dose:.1f}` would change the text without changing the span."""
        with pytest.raises(ValueError, match="format spec"):
            render("{age:>3}", {"age": leaf("age", "5")})
        with pytest.raises(ValueError, match="format spec"):
            render("{age!r}", {"age": leaf("age", "5")})

    def test_an_unknown_span_kind_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown span kind"):
            leaf("shoe_size", "9")

    def test_template_fields(self) -> None:
        assert template_fields("a {x} b {y}{x}") == {"x", "y"}


class TestSpanKinds:
    def test_the_literal_type_and_the_kind_table_agree(self) -> None:
        assert set(typing.get_args(NoteSpanKind)) == set(SPAN_KINDS)

    def test_identifying_kinds_are_the_ones_flagged(self) -> None:
        assert IDENTIFYING_SPAN_KINDS == {kind for kind, flag in SPAN_KINDS.items() if flag}
        for kind in ("patient_given_name", "patient_family_name", "date_of_birth", "nhs_number", "record_number", "kin_given_name", "kin_family_name", "clinician_family_name"):
            assert kind in IDENTIFYING_SPAN_KINDS
        for kind in ("medication", "lab_value", "diagnosis", "icd10", "symptom", "alcohol_category"):
            assert kind not in IDENTIFYING_SPAN_KINDS


# --------------------------------------------------------------------------------------
# Job titles
# --------------------------------------------------------------------------------------


class TestMedicalJobTitles:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_locale_titles_every_role(self, locale: str) -> None:
        assert list(_job_titles(locale)) == list(JOB_ROLE_IDS)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_titles_are_non_empty_pairs_distinct_across_roles(self, locale: str) -> None:
        titles = _job_titles(locale)
        for role, pair in titles.items():
            assert len(pair) == 2 and all(title.strip() == title and title for title in pair), (locale, role)
        for index in (0, 1):
            forms = [pair[index] for pair in titles.values()]
            duplicates = sorted(title for title, count in Counter(forms).items() if count > 1)
            assert not duplicates, f"{locale} uses one title for two roles: {duplicates}"

    def test_english_titles_do_not_inflect(self) -> None:
        assert all(female == male for female, male in _job_titles("en_US").values())

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_titles_are_actually_translated(self, locale: str) -> None:
        base = _job_titles("en_US")
        copied = [role for role, pair in _job_titles(locale).items() if pair[1] == base[role][1]]
        assert len(copied) <= len(base) // 4, f"{locale} looks copied from English: {copied}"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_the_method_returns_this_locales_titles(self, locale: str) -> None:
        fake = _fake(locale, seed=11)
        allowed = {title for pair in _job_titles(locale).values() for title in pair}
        assert {fake.medical_job_title() for _ in range(300)} <= allowed

    def test_role_and_sex_select_the_exact_form(self) -> None:
        fake = _fake("de_DE")
        assert fake.medical_job_title(role="consultant_cardiologist", sex="female") == "Oberärztin Kardiologie"
        assert fake.medical_job_title(role="consultant_cardiologist", sex="MALE") == "Oberarzt Kardiologie"
        assert fake.medical_job_title(role="midwife", sex="male") == "Hebamme"

    def test_both_forms_are_reached_without_a_sex(self) -> None:
        fake = _fake("es_ES", seed=3)
        assert {fake.medical_job_title(role="staff_nurse") for _ in range(60)} == {"Enfermera", "Enfermero"}

    @pytest.mark.parametrize("arguments", [{"role": "surgeon"}, {"role": "Consultant Psychiatrist"}, {"sex": "unknown"}, {"sex": "f"}])
    def test_unknown_arguments_raise(self, arguments: dict[str, str]) -> None:
        with pytest.raises(ValueError):
            _fake("en_US").medical_job_title(**arguments)

    def test_reproducible_under_seed(self) -> None:
        assert [_fake("fr_FR", 5).medical_job_title() for _ in range(3)] == [_fake("fr_FR", 5).medical_job_title() for _ in range(3)]

    def test_note_authors_are_doctors(self) -> None:
        assert set(NOTE_AUTHOR_ROLE_IDS) < set(JOB_ROLE_IDS)
        doctors = {"general_practitioner", "specialty_registrar"} | {role for role in JOB_ROLE_IDS if role.startswith("consultant_")}
        assert set(NOTE_AUTHOR_ROLE_IDS) <= doctors, "a note ends in a diagnosis, so a doctor signs it"

    @pytest.mark.parametrize(
        ("icd10", "age", "expected"),
        [
            ("F32.9", 40, {"general_practitioner", "specialty_registrar", "consultant_psychiatrist"}),
            ("I50.9", 60, {"general_practitioner", "specialty_registrar", "consultant_cardiologist"}),
            ("G40.909", 30, {"general_practitioner", "specialty_registrar", "consultant_neurologist"}),
            ("E11.9", 50, {"general_practitioner", "specialty_registrar"}),
            ("E11.9", 74, {"general_practitioner", "specialty_registrar"}),
            ("E11.9", 75, {"general_practitioner", "specialty_registrar", "consultant_geriatrician"}),
            ("F03.90", 80, {"general_practitioner", "specialty_registrar", "consultant_psychiatrist", "consultant_geriatrician"}),
            ("J05.0", 3, {"consultant_paediatrician", "general_practitioner"}),
            ("F32.9", 17, {"consultant_paediatrician", "general_practitioner"}),
            ("F32.9", 18, {"general_practitioner", "specialty_registrar", "consultant_psychiatrist"}),
        ],
    )
    def test_the_signer_is_someone_who_would_see_the_patient(self, icd10: str, age: int, expected: set[str]) -> None:
        roles = note_author_roles(icd10, age, ADULT_AGE_RANGE[0])
        assert set(roles) == expected and len(roles) == len(expected)
        assert set(roles) <= set(NOTE_AUTHOR_ROLE_IDS)


# --------------------------------------------------------------------------------------
# Next of kin
# --------------------------------------------------------------------------------------


class TestNextOfKin:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_locale_names_every_relationship(self, locale: str) -> None:
        words = _relationships(locale)
        assert list(words) == list(KIN_RELATIONSHIPS)
        assert all(word.strip() == word and word for word in words.values())

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_relationships_are_actually_translated(self, locale: str) -> None:
        base = _relationships("en_US")
        copied = [key for key, word in _relationships(locale).items() if word == base[key]]
        assert len(copied) <= len(base) // 4, f"{locale} looks copied from English: {copied}"

    def test_every_age_has_a_relationship(self) -> None:
        for age in range(PATIENT_AGE_RANGE[0], ADULT_AGE_RANGE[1] + 1):
            fitting = [rule for rule in KIN_RELATIONSHIPS.values() if rule["min_patient_age"] <= age and (rule["max_patient_age"] is None or age <= rule["max_patient_age"])]
            assert fitting, f"no relationship fits a patient of {age}"

    @pytest.mark.parametrize("age", [3, 17, 25, 50, 85])
    def test_the_age_window_is_respected(self, age: int) -> None:
        fake = _fake("en_US", seed=age)
        provider = _provider(fake)
        drawn = {provider._kin_relationship_id(age) for _ in range(400)}
        for relationship in drawn:
            rule = KIN_RELATIONSHIPS[relationship]
            assert rule["min_patient_age"] <= age and (rule["max_patient_age"] is None or age <= rule["max_patient_age"]), (age, relationship)
        if age >= 85:
            assert not {"mother", "father"} & drawn
        if age < 18:
            assert not {"wife", "husband", "daughter", "son", "female_carer"} & drawn

    def test_the_method_returns_a_word_for_a_fitting_relationship(self) -> None:
        fake = _fake("de_DE", seed=8)
        words = _relationships("de_DE")
        allowed = {words[key] for key, rule in KIN_RELATIONSHIPS.items() if rule["min_patient_age"] <= 90 and (rule["max_patient_age"] is None or 90 <= rule["max_patient_age"])}
        assert {fake.next_of_kin_relationship(patient_age=90) for _ in range(200)} <= allowed
        assert {fake.next_of_kin_relationship() for _ in range(400)} == set(words.values())

    def test_a_negative_age_raises(self) -> None:
        with pytest.raises(ValueError):
            _fake("en_US").next_of_kin_relationship(patient_age=-1)


# --------------------------------------------------------------------------------------
# Facilities
# --------------------------------------------------------------------------------------


class TestFacilityNames:
    def test_generated_modules_are_up_to_date(self) -> None:
        assert _facility_generator.main(["--check"]) == 0

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_no_shipped_place_fails_any_screen(self, locale: str) -> None:
        """The whole shipped set, entry by entry; never a sample of the generator."""
        faker_places = _facility_generator.faker_place_names()
        failing = {place: _facility_generator.screen(_script_locale(locale), place, faker_places) for _, place in _facilities(locale)}
        assert {place: reasons for place, reasons in failing.items() if reasons} == {}

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_name_is_a_pattern_around_its_reviewed_place(self, locale: str) -> None:
        script_locale = _script_locale(locale)
        facilities = _facilities(locale)
        assert list(facilities) == sorted(set(facilities)), "the generated list must be sorted and deduplicated"
        reviewed = set(_facility_generator.REVIEWED_PLACES[script_locale])
        patterns = _facility_generator.FACILITY_PATTERNS[script_locale]
        for name, place in facilities:
            assert place in reviewed, (locale, place)
            assert name in {pattern.format(place=place) for pattern in patterns}, (locale, name)
        assert len({name for name, _ in facilities}) == len(facilities)
        assert len(facilities) >= 30

    def test_every_denylist_entry_has_a_recorded_reason(self) -> None:
        source = (Path(__file__).resolve().parent.parent / "scripts" / "generate_facility_names.py").read_text(encoding="utf-8")
        block = source.split("FACILITY_PLACE_DENYLIST: tuple[str, ...] = (", 1)[1].split("\n)", 1)[0]
        entries = [line.strip() for line in block.splitlines() if line.strip().startswith('"')]
        assert entries, "the denylist block was not found"
        assert [entry for entry in entries if "#" not in entry] == []

    def test_the_screens_reject_what_they_are_for(self) -> None:
        places = _facility_generator.faker_place_names()
        screen = _facility_generator.screen
        assert "listed in FACILITY_PLACE_DENYLIST" in screen("en", "Fairfield", places)
        assert any("Faker" in reason for reason in screen("de_DE", "Pegnitz", places))
        assert any("Chinese place name" in reason for reason in screen("zh_CN", "京", places))
        assert any("elision" in reason for reason in screen("fr_FR", "Aurelle", places))
        assert screen("de_DE", "Tannwalde", places) == []

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_the_provider_declares_its_own_list(self, locale: str) -> None:
        provider = _provider_class(locale)
        assert "healthcare_facilities" in provider.__dict__
        assert provider.healthcare_facilities == _facilities(locale)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_facility_address_is_in_the_facilitys_town(self, locale: str) -> None:
        fake = _fake(locale, seed=21)
        towns = dict(_facilities(locale))
        for _ in range(100):
            facility = fake.healthcare_facility()
            assert facility["name"] in towns
            assert towns[facility["name"]] in facility["address"]
            assert facility["address"].strip() == facility["address"] and "\n" in facility["address"]

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_facility_name_draws_only_from_the_list(self, locale: str) -> None:
        fake = _fake(locale, seed=2)
        names = {name for name, _ in _facilities(locale)}
        drawn = {fake.healthcare_facility_name() for _ in range(500)}
        assert drawn <= names and len(drawn) > len(names) // 2

    def test_reproducible_under_seed(self) -> None:
        assert _fake("es_ES", 9).healthcare_facility() == _fake("es_ES", 9).healthcare_facility()


# --------------------------------------------------------------------------------------
# Note templates: parity and placeholder discipline
# --------------------------------------------------------------------------------------


class TestNoteLanguageParity:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_slot_is_phrased_at_least_twice(self, locale: str) -> None:
        templates = _language(locale)["templates"]
        assert list(templates) == list(NOTE_SLOTS)
        for slot, variants in templates.items():
            assert len(variants) >= 2 and len(set(variants)) == len(variants), (locale, slot)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_template_uses_exactly_what_its_slot_allows(self, locale: str) -> None:
        for slot, variants in _language(locale)["templates"].items():
            required, optional = NOTE_SLOT_FIELDS[slot]
            for template in variants:
                fields = template_fields(template)
                assert required <= fields, f"{locale} {slot}: {template!r} is missing {sorted(required - fields)}"
                assert fields <= required | optional, f"{locale} {slot}: {template!r} uses {sorted(fields - required - optional)}"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_drinkers_alcohol_line_states_a_quantity(self, locale: str) -> None:
        for template in _language(locale)["templates"]["alcohol"]:
            assert template_fields(template) & {"alcohol_units", "alcohol_grams"}, (locale, template)

    def test_only_the_english_note_carries_an_nhs_number(self) -> None:
        for template in _language("en_US")["templates"]["identity"]:
            assert "nhs_number" in template_fields(template)
        for locale in NON_ENGLISH_LOCALES:
            for slot_templates in _language(locale)["templates"].values():
                for template in slot_templates:
                    assert "nhs_number" not in template_fields(template), (locale, template)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_template_renders_with_exact_spans(self, locale: str) -> None:
        """Every variant, not only the ones a seeded run happens to pick."""
        fragments = {field: leaf("age", f"<{field}>") for _, (required, optional) in NOTE_SLOT_FIELDS.items() for field in required | optional}
        for slot, variants in _language(locale)["templates"].items():
            for template in variants:
                rendered = render(template, fragments)
                assert len(rendered.spans) == len([field for _, field, _, _ in Formatter().parse(template) if field])
                for _, start, end, value in rendered.spans:
                    assert rendered.text[start:end] == value, (locale, slot, template)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_composite_layouts_use_exactly_their_fields(self, locale: str) -> None:
        language = _language(locale)
        assert template_fields(language["full_name"]) == NAME_FIELDS
        assert set(language["patient_references"]) == {"female", "male"}
        for forms in language["patient_references"].values():
            assert forms and all(template_fields(form) and template_fields(form) <= NAME_FIELDS for form in forms)
        for key, fields in LINE_FIELDS.items():
            assert template_fields(language[key]) == fields, (locale, key)
        assert template_fields(language["facility_address"]) == FACILITY_ADDRESS_FIELDS
        for layout in language["date_formats"]:
            date_fields = template_fields(layout)
            assert date_fields <= DATE_FIELDS and "yyyy" in date_fields and date_fields & {"d", "dd"} and date_fields & {"m", "mm", "month"}, (locale, layout)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_shorthand_covers_every_route_frequency_and_unit(self, locale: str) -> None:
        language = _language(locale)
        assert set(language["route_shorthand"]) == set(ROUTE_IDS)
        assert set(language["frequency_shorthand"]) == set(FREQUENCY_IDS)
        assert set(language["unit_words"]) == {ladder["unit"] for ladder in DOSE_LADDERS.values()}
        assert all(value.strip() for key in ("route_shorthand", "frequency_shorthand", "unit_words") for value in language[key].values())

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_month_names_and_decimal_separator(self, locale: str) -> None:
        language = _language(locale)
        assert len(language["month_names"]) == 12 and len(set(language["month_names"])) == 12
        assert language["decimal_separator"] in {".", ","}

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_templates_are_actually_translated(self, locale: str) -> None:
        base = _language("en_US")["templates"]
        copied = [slot for slot, variants in _language(locale)["templates"].items() if set(variants) & set(base[slot])]
        assert len(copied) <= 1, f"{locale} looks copied from English: {copied}"

    def test_zh_cn_new_data_contains_no_japanese_kana(self) -> None:
        language = _language("zh_CN")
        strings = [template for variants in language["templates"].values() for template in variants]
        strings += [title for pair in _job_titles("zh_CN").values() for title in pair]
        strings += list(_relationships("zh_CN").values()) + [name for name, _ in _facilities("zh_CN")]
        assert [value for value in strings if JAPANESE_KANA_RE.search(value)] == []

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_provider_declares_its_own_words(self, locale: str) -> None:
        """A locale that forgot one would silently write English notes."""
        provider = _provider_class(locale)
        assert provider.__dict__["note_language"] is _language(locale)
        assert provider.__dict__["medical_job_titles"] is _job_titles(locale)
        assert provider.__dict__["next_of_kin_relationships"] is _relationships(locale)

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_no_locale_ships_its_own_note_structure(self, locale: str) -> None:
        package = Path(importlib.import_module(_package(locale)).__file__).parent
        assert not (package / "clinical_notes.py").exists()


# --------------------------------------------------------------------------------------
# Generated notes: exact spans and consistency with the patient
# --------------------------------------------------------------------------------------


def _check_spans(note: dict[str, Any]) -> None:
    text = note["text"]
    previous_end = 0
    for span in note["spans"]:
        assert set(span) == {"kind", "start", "end", "value", "identifying"}
        assert text[span["start"] : span["end"]] == span["value"], span
        assert span["value"], span
        assert span["start"] >= previous_end, f"overlapping or unordered span {span}"
        assert span["identifying"] is SPAN_KINDS[span["kind"]]
        previous_end = span["end"]


def _check_against_record(locale: str, note: dict[str, Any], provider: HealthcareProvider) -> None:
    record = note["patient"]
    language = _language(locale)
    kinds = Counter(span["kind"] for span in note["spans"])

    for kind in ("patient_given_name", "patient_family_name", "date_of_birth", "record_number", "kin_given_name", "kin_family_name", "kin_relationship", "facility", "note_date"):
        assert kinds[kind] >= 1, (locale, kind, note["text"])
    for kind in ("age", "symptom", "alcohol_category", "lab_analyte", "lab_value", "diagnosis", "icd10", "clinician_given_name", "clinician_family_name", "job_title"):
        assert kinds[kind] == 1, (locale, kind, note["text"])
    assert kinds["nhs_number"] == (1 if locale == "en_US" else 0)
    for kind in ("patient_given_name", "patient_family_name"):
        assert len(set(_values(note, kind))) == 1, "the patient's name must be one name throughout"

    assert _values(note, "diagnosis") == [record["disease"]]
    assert _values(note, "icd10") == [record["icd10"]]
    assert _values(note, "age") == [str(record["age"])]
    assert _values(note, "symptom")[0] in record["symptoms"]
    assert _values(note, "date_of_birth")[0] in _date_renderings(locale, record["date_of_birth"])
    assert _values(note, "note_date")[0] in _date_renderings(locale, REFERENCE_DATE)
    low, high = RECORD_NUMBER_RANGE
    assert low <= int(_values(note, "record_number")[0]) <= high
    for number in _values(note, "nhs_number"):
        assert number.startswith(NHS_TEST_RANGE_PREFIX) and nhs_number_is_valid(number)

    relationship_word = _values(note, "kin_relationship")[0]
    fitting = {
        _relationships(locale)[key]
        for key, rule in KIN_RELATIONSHIPS.items()
        if rule["min_patient_age"] <= record["age"] and (rule["max_patient_age"] is None or record["age"] <= rule["max_patient_age"])
    }
    assert relationship_word in fitting

    signer_titles = {title for role in note_author_roles(record["icd10"], record["age"], ADULT_AGE_RANGE[0]) for title in _job_titles(locale)[role]}
    assert _values(note, "job_title")[0] in signer_titles
    assert _values(note, "facility")[0] in {name for name, _ in _facilities(locale)}

    category = _values(note, "alcohol_category")[0]
    quantities = _values(note, "alcohol_units") + _values(note, "alcohol_grams")
    non_drinker = provider.alcohol_intake_category(0)
    if category == non_drinker:
        assert quantities in ([], ["0"]), "a non-drinker's line states no quantity, or zero"
    else:
        assert len(quantities) == 1 and int(quantities[0]) > 0, f"a drinker's line must state how much: {note['text']}"
    for units in _values(note, "alcohol_units"):
        assert category == provider.alcohol_intake_category(int(units))
    for grams in _values(note, "alcohol_grams"):
        assert int(grams) % int(ALCOHOL_UNIT_GRAMS) == 0
        assert category == provider.alcohol_intake_category(int(grams) // int(ALCOHOL_UNIT_GRAMS))

    separator = language["decimal_separator"]
    analyte, value = _values(note, "lab_analyte")[0], _values(note, "lab_value")[0]
    matching = [result for result in record["lab_panel"] if result["analyte"] == analyte]
    assert matching and float(value.replace(separator, ".")) == matching[0]["value"]
    if any(result["flag"] != provider.clinical_labels["flag_normal"] for result in record["lab_panel"]):
        assert matching[0]["flag"] != provider.clinical_labels["flag_normal"], "an abnormal result is preferred when the panel has one"

    medications = _values(note, "medication")
    assert len(medications) == (1 if record["medication_orders"] else 0)
    for medication in medications:
        assert medication in {order["medication"] for order in record["medication_orders"]}

    scores = _values(note, "assessment_score")
    assert scores == ([str(record["assessment"]["score"])] if "assessment" in record else [])


class TestClinicalNotes:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_spans_are_exact_and_the_note_agrees_with_its_record(self, locale: str) -> None:
        """Thousands of seeded notes in total: the ground truth must never be off by one."""
        fake = _fake(locale, seed=1234)
        provider = _provider(fake)
        alcohol_branches: Counter[str] = Counter()
        shared_family_names = 0
        for _ in range(DRAWS_PER_LOCALE):
            note = fake.clinical_note(reference_date=REFERENCE_DATE)
            _check_spans(note)
            _check_against_record(locale, note, provider)
            alcohol_branches["units" if _values(note, "alcohol_units") or _values(note, "alcohol_grams") else "none"] += 1
            shared_family_names += _values(note, "kin_family_name")[0] == _values(note, "patient_family_name")[0]
        assert alcohol_branches["none"] > 0 and alcohol_branches["units"] > 0
        assert 0 < shared_family_names < DRAWS_PER_LOCALE

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_bare_patient_gets_a_consistent_note(self, locale: str) -> None:
        fake = _fake(locale, seed=77)
        interventions = set(_provider(fake).non_drug_interventions)
        for _ in range(150):
            patient = fake.patient(reference_date=REFERENCE_DATE)
            if patient["age"] < ADULT_AGE_RANGE[0]:
                continue
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)
            _check_spans(note)
            assert note["patient"] is patient
            assert _values(note, "diagnosis") == [patient["disease"]]
            drugs = [medication for medication in patient["medications"] if medication not in interventions]
            assert len(_values(note, "medication")) == (1 if drugs else 0)
            assert set(_values(note, "medication")) <= set(drugs)
            scored = patient["icd10"].startswith("F") or patient["icd10"] == "G30.9"
            assert bool(_values(note, "assessment_score")) == scored, patient["icd10"]

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_lines_follow_the_skeleton_order(self, locale: str) -> None:
        """Each line's marked values come in NOTE_SLOTS order, one line per slot used."""
        slot_of = {
            "facility": "header",
            "note_date": "header",
            "record_number": "identity",
            "kin_relationship": "kin",
            "symptom": "presentation",
            "alcohol_category": "alcohol",
            "medication": "medication_current",
            "lab_value": "lab",
            "assessment_score": "assessment",
            "diagnosis": "impression",
            "job_title": "signature",
        }
        rank = {slot: index for index, slot in enumerate(NOTE_SLOTS)}
        fake = _fake(locale, seed=4)
        for _ in range(60):
            note = fake.clinical_note(reference_date=REFERENCE_DATE)
            ranks = [rank[slot_of[span["kind"]]] for span in note["spans"] if span["kind"] in slot_of]
            assert ranks == sorted(ranks), note["text"]
            used = len(set(ranks))
            # Every slot outside OPTIONAL_NOTE_SLOTS is always written, the alcohol pair once.
            assert used >= len(NOTE_SLOTS) - len(OPTIONAL_NOTE_SLOTS) - 1
            assert note["text"].count("\n") + 1 == used, note["text"]

    def test_reproducible_under_seed(self) -> None:
        first = _fake("pt_BR", 99).clinical_note(reference_date=REFERENCE_DATE)
        second = _fake("pt_BR", 99).clinical_note(reference_date=REFERENCE_DATE)
        assert first["text"] == second["text"] and first["spans"] == second["spans"]
        assert _fake("pt_BR", 100).clinical_note(reference_date=REFERENCE_DATE)["text"] != first["text"]

    def test_the_passed_record_is_returned_unchanged(self) -> None:
        fake = _fake("en_US", seed=6)
        record = fake.patient_record(disease="Depression", reference_date=REFERENCE_DATE)
        snapshot = repr(record)
        note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)
        assert note["patient"] is record and repr(record) == snapshot
        assert _values(note, "assessment_score") == [str(record["assessment"]["score"])]

    def test_an_undosed_order_is_written_without_a_dose(self) -> None:
        fake = _fake("en_US", seed=6)
        record = fake.patient_record(disease="Depression", reference_date=REFERENCE_DATE)
        record["medication_orders"] = [{"medication": "Antibiotics", "dose": None, "unit": None, "route": None, "frequency": None, "status": "Current"}]
        note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)
        line = next(line for line in note["text"].split("\n") if "Antibiotics" in line)
        assert "None" not in line and not re.search(r"\d", line)

    def test_the_medication_line_is_written_in_the_locales_shorthand(self) -> None:
        fake = _fake("de_DE", seed=6)
        record = fake.patient_record(disease="Diabetes mellitus Typ 2", reference_date=REFERENCE_DATE)
        labels = _provider(fake).clinical_labels
        record["medication_orders"] = [
            {"medication": "Metformin", "dose": 850, "unit": "mg", "route": labels["route_oral"], "frequency": labels["frequency_twice_daily"], "status": labels["medication_status_current"]},
        ]
        assert "Metformin 850 mg p.o. 1-0-1" in fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)["text"]

    def test_decimal_values_use_the_locales_separator(self) -> None:
        fake = _fake("fr_FR", seed=6)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        labels = _provider(fake).clinical_labels
        record["lab_panel"] = [{"analyte": labels["tsh"], "value": 7.5, "unit": "mIU/L", "reference_low": 0.4, "reference_high": 4.0, "flag": labels["flag_high"]}]
        note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)
        assert _values(note, "lab_value") == ["7,50"]
        assert f"{labels['tsh']} 7,50 mIU/L ({labels['flag_high']})" in note["text"]

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    @pytest.mark.parametrize("flag", ["flag_normal", "flag_high"])
    def test_a_dimensionless_result_is_written_without_a_unit(self, locale: str, flag: str) -> None:
        fake = _fake(locale, seed=6)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        labels = _provider(fake).clinical_labels
        record["lab_panel"] = [{"analyte": labels["inr"], "value": 1.1, "unit": "ratio", "reference_low": 0.8, "reference_high": 1.2, "flag": labels[flag]}]
        note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)
        value = _values(note, "lab_value")[0]
        assert f"{labels['inr']} {value}" in note["text"]
        assert "ratio" not in note["text"]

    def test_the_default_reference_date_is_today(self) -> None:
        note = _fake("en_US", seed=1).clinical_note()
        assert _values(note, "note_date")[0] in _date_renderings("en_US", date.today())


class TestNotesAboutAKnownPatient:
    """A caller with its own patient table writes several notes about one person."""

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_identifiers_passed_in_are_written_and_marked_exactly(self, locale: str) -> None:
        fake = _fake(locale, seed=21)
        nhs = {"nhs_number": "999 000 0018"} if locale == "en_US" else {}
        for _ in range(40):
            note = fake.clinical_note(reference_date=REFERENCE_DATE, given_name="Zebedee", family_name="Quarrington-Vale", record_number=4_242, **nhs)
            _check_spans(note)
            assert set(_values(note, "patient_given_name")) <= {"Zebedee"}
            assert set(_values(note, "patient_family_name")) == {"Quarrington-Vale"}
            assert _values(note, "record_number") == ["4242"]
            assert _values(note, "nhs_number") == (["999 000 0018"] if nhs else [])

    def test_a_series_of_notes_names_the_same_person(self) -> None:
        fake = _fake("en_US", seed=8)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        identity = {"given_name": "Ada", "family_name": "Pennington", "nhs_number": fake.nhs_number(), "record_number": "55501234"}
        notes = [fake.clinical_note(patient=record, reference_date=REFERENCE_DATE, **identity) for _ in range(5)]
        for note in notes:
            assert _values(note, "patient_family_name")[0] == "Pennington"
            assert _values(note, "nhs_number") == [identity["nhs_number"]]
            assert _values(note, "record_number") == ["55501234"]
            assert _values(note, "diagnosis") == [record["disease"]]
        assert len({note["text"] for note in notes}) > 1, "the rest of each note still varies"

    def test_a_partial_override_invents_the_rest(self) -> None:
        note = _fake("en_US", seed=3).clinical_note(reference_date=REFERENCE_DATE, family_name="Okonkwo")
        assert set(_values(note, "patient_family_name")) == {"Okonkwo"}
        assert _values(note, "patient_given_name") and _values(note, "patient_given_name")[0] != "Okonkwo"
        number = _values(note, "nhs_number")[0]
        assert number.startswith(NHS_TEST_RANGE_PREFIX) and nhs_number_is_valid(number)


class TestNotesAboutChildren:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_locale_can_refer_to_a_child_by_name(self, locale: str) -> None:
        for sex, references in _language(locale)["patient_references"].items():
            assert any("given" in template_fields(reference) for reference in references), (locale, sex)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_childs_note_keeps_every_identifier_and_no_adult_data(self, locale: str) -> None:
        fake = _fake(locale, seed=5)
        provider = _provider(fake)
        paediatric = [name for name, data in provider.disease_correlations.items() if data["icd10"] in {"J05.0", "J21.9"}]
        assert paediatric, "the catalogue has early-childhood conditions"
        language = _language(locale)
        titled = {reference for sex in ("female", "male") for reference in language["patient_references"][sex] if "given" not in template_fields(reference)}
        seen_ages = set()
        for index in range(120):
            patient = fake.patient(disease=paediatric[index % len(paediatric)], reference_date=REFERENCE_DATE)
            assert patient["age"] < ADULT_AGE_RANGE[0]
            seen_ages.add(patient["age"])
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)
            _check_spans(note)
            kinds = Counter(span["kind"] for span in note["spans"])
            for kind in ("patient_given_name", "patient_family_name", "date_of_birth", "record_number", "kin_given_name", "kin_relationship", "facility", "note_date", "diagnosis"):
                assert kinds[kind] >= 1, (locale, kind, note["text"])
            assert kinds["nhs_number"] == (1 if locale == "en_US" else 0)
            for kind in ("alcohol_category", "alcohol_units", "alcohol_grams", "medication", "lab_analyte", "lab_value", "assessment_score"):
                assert kinds[kind] == 0, (locale, kind, note["text"])
            assert note["text"].count("\n") + 1 == len(NOTE_SLOTS) - len(ADULT_ONLY_NOTE_SLOTS)
            signers = {title for role in ("consultant_paediatrician", "general_practitioner") for title in _job_titles(locale)[role]}
            assert _values(note, "job_title")[0] in signers
            fitting = {_relationships(locale)[key] for key, rule in KIN_RELATIONSHIPS.items() if rule["min_patient_age"] <= patient["age"]}
            assert _values(note, "kin_relationship")[0] in fitting
            for reference in titled:
                prefix = reference.replace("{family}", "").replace("{given}", "").strip()
                assert not re.search(rf"(^|\W){re.escape(prefix)}\s*{re.escape(_values(note, 'patient_family_name')[0])}", note["text"]) or prefix == "", (prefix, note["text"])
        assert len(seen_ages) > 1

    def test_an_adolescent_gets_a_childs_note_and_an_adult_does_not(self) -> None:
        fake = _fake("en_US", seed=2)
        for age, adult in ((17, False), (18, True)):
            patient = fake.patient(disease="Depression", reference_date=REFERENCE_DATE)
            patient["age"] = age
            patient["date_of_birth"] = date(REFERENCE_DATE.year - age, 1, 1)
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)
            assert bool(_values(note, "alcohol_category")) is adult


class TestClinicalNoteErrors:
    def test_unknown_disease_raises(self) -> None:
        fake = _fake("fr_FR", seed=1)
        english = _fake("en_US", seed=1).patient(disease="Type 2 Diabetes", reference_date=REFERENCE_DATE)
        with pytest.raises(ValueError, match="not found"):
            fake.clinical_note(patient=english, reference_date=REFERENCE_DATE)

    def test_a_code_that_is_not_the_diseases_raises(self) -> None:
        fake = _fake("en_US", seed=1)
        patient = fake.patient(disease="Type 2 Diabetes", reference_date=REFERENCE_DATE)
        patient["icd10"] = "I10"
        with pytest.raises(ValueError, match="ICD-10"):
            fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)

    @pytest.mark.parametrize("argument", ["given_name", "family_name", "nhs_number", "record_number"])
    @pytest.mark.parametrize("blank", ["", "   "])
    def test_a_blank_identifier_raises(self, argument: str, blank: str) -> None:
        with pytest.raises(ValueError, match=f"{argument} must not be blank"):
            _fake("en_US", seed=1).clinical_note(reference_date=REFERENCE_DATE, **{argument: blank})

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_an_nhs_number_for_a_note_without_one_raises(self, locale: str) -> None:
        with pytest.raises(ValueError, match="no NHS Number"):
            _fake(locale, seed=1).clinical_note(reference_date=REFERENCE_DATE, nhs_number="943 476 5919")

    def test_a_negative_age_raises(self) -> None:
        fake = _fake("en_US", seed=1)
        patient = fake.patient(disease="Type 2 Diabetes", reference_date=REFERENCE_DATE)
        patient["age"] = -1
        with pytest.raises(ValueError, match="must not be negative"):
            fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)

    def test_a_patient_who_is_not_their_age_on_the_reference_date_raises(self) -> None:
        fake = _fake("en_US", seed=1)
        patient = fake.patient(disease="Type 2 Diabetes", reference_date=REFERENCE_DATE)
        with pytest.raises(ValueError, match="reference_date"):
            fake.clinical_note(patient=patient, reference_date=date(REFERENCE_DATE.year + 2, 1, 1))

    @pytest.mark.parametrize("field", ["route", "frequency", "status"])
    def test_an_order_labelled_in_another_language_raises(self, field: str) -> None:
        fake = _fake("de_DE", seed=1)
        record = fake.patient_record(disease="Diabetes mellitus Typ 2", reference_date=REFERENCE_DATE)
        english = {"route": "Oral", "frequency": "Twice daily", "status": "Current"}
        labels = _provider(fake).clinical_labels
        order = {"medication": "Metformin", "dose": 850, "unit": "mg", "route": labels["route_oral"], "frequency": labels["frequency_twice_daily"], "status": labels["medication_status_current"]}
        order[field] = english[field]
        record["medication_orders"] = [order]
        with pytest.raises(ValueError, match="another locale"):
            fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)

    def test_a_lab_result_labelled_in_another_language_raises(self) -> None:
        fake = _fake("es_ES", seed=1)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        record["lab_panel"] = [{"analyte": "Sodium", "value": 140, "unit": "mmol/L", "reference_low": 135, "reference_high": 145, "flag": "Normal"}]
        with pytest.raises(ValueError, match="another locale"):
            fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)

    def test_a_label_of_the_wrong_kind_raises(self) -> None:
        """A real label, but a flag where an analyte belongs."""
        fake = _fake("en_US", seed=1)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        record["lab_panel"] = [{"analyte": "High", "value": 140, "unit": "mmol/L", "reference_low": 135, "reference_high": 145, "flag": "High"}]
        with pytest.raises(ValueError, match="analyte"):
            fake.clinical_note(patient=record, reference_date=REFERENCE_DATE)


class TestStandaloneLines:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_facility_address_is_the_name_over_the_address(self, locale: str) -> None:
        fake = _fake(locale, seed=12)
        names = {name: place for name, place in _facilities(locale)}
        for _ in range(30):
            name, *address = fake.healthcare_facility_address().split("\n")
            assert name in names
            assert names[name] in "\n".join(address), "the address is in the facility's own town"
            assert address and all(line.strip() for line in address)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_an_alcohol_history_agrees_with_its_units(self, locale: str) -> None:
        fake = _fake(locale, seed=13)
        provider = _provider(fake)
        for units in (0, 1, 14, 35, 80):
            text = fake.alcohol_history(units=units)
            assert provider.alcohol_intake_category(units) in text
            if units:
                assert str(units) in text or str(round(units * ALCOHOL_UNIT_GRAMS)) in text, text
        drawn = {fake.alcohol_history() for _ in range(60)}
        assert len(drawn) > 10 and all("{" not in text for text in drawn)

    def test_a_negative_alcohol_intake_raises(self) -> None:
        with pytest.raises(ValueError, match="must not be negative"):
            _fake("en_US", seed=1).alcohol_history(units=-1)

    def test_an_alcohol_history_is_the_line_a_note_writes(self) -> None:
        fake = _fake("en_US", seed=14)
        phrasings = _language("en_US")["templates"]
        line = fake.alcohol_history(units=14)
        assert any(render(template, _provider(fake)._alcohol_fragments(14)).text == line for template in phrasings["alcohol"])
