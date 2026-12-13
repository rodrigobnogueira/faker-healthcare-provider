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
    MAX_NOTE_WORDS,
    NAME_FIELDS,
    NOTE_AUTHOR_ROLE_IDS,
    NOTE_SLOT_FIELDS,
    NOTE_SLOTS,
    OPTIONAL_NOTE_SLOTS,
    PADDING_SLOT_FIELDS,
    PADDING_SLOTS,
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
from faker_healthcare.clinical_values import ADULT_AGE_RANGE, ALCOHOL_UNIT_GRAMS, PATIENT_AGE_RANGE, VITAL_DEFINITIONS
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


def _job_titles(locale: str) -> dict[str, tuple[str, str, str]]:
    titles: dict[str, tuple[str, str, str]] = _module(locale, "constants").MEDICAL_JOB_TITLES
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
    def test_titles_are_non_empty_triples_distinct_across_roles(self, locale: str) -> None:
        titles = _job_titles(locale)
        for role, forms in titles.items():
            assert len(forms) == 3 and all(title.strip() == title and title for title in forms), (locale, role)
        for index in (0, 1, 2):
            column = [forms[index] for forms in titles.values()]
            duplicates = sorted(title for title, count in Counter(column).items() if count > 1)
            assert not duplicates, f"{locale} uses one title for two roles: {duplicates}"

    def test_english_titles_do_not_inflect(self) -> None:
        assert all(female == male == neutral for female, male, neutral in _job_titles("en_US").values())

    def test_chinese_titles_do_not_inflect(self) -> None:
        assert all(female == male == neutral for female, male, neutral in _job_titles("zh_CN").values())

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_an_uninflected_title_is_its_own_neutral_form(self, locale: str) -> None:
        """Where the female and male titles are one word (Hebamme, Fisioterapeuta), that
        word already serves everyone and the neutral form must not invent another."""
        for role, (female, male, neutral) in _job_titles(locale).items():
            if female == male:
                assert neutral == female, (locale, role)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_x_selects_the_neutral_form_case_insensitively(self, locale: str) -> None:
        fake = _fake(locale)
        for role, (_, _, neutral) in _job_titles(locale).items():
            assert fake.medical_job_title(role=role, sex="x") == neutral
            assert fake.medical_job_title(role=role, sex="X") == neutral

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_default_draw_never_returns_a_neutral_only_form(self, locale: str) -> None:
        """The neutral form is opt-in, like the sex it serves; default output is unchanged."""
        fake = _fake(locale, seed=12)
        binary = {title for female, male, _ in _job_titles(locale).values() for title in (female, male)}
        assert {fake.medical_job_title() for _ in range(600)} <= binary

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
        assert fake.medical_job_title(role="staff_nurse", sex="x") == "Pflegefachperson"
        assert fake.medical_job_title(role="ward_manager", sex="x") == "Stationsleitung"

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
        assert set(language["patient_references"]) == {"female", "male", "x"}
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
        titled = {reference for references in language["patient_references"].values() for reference in references if "given" not in template_fields(reference)}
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


# What an x patient's note must never call them, per locale: gendered pronouns, honorifics
# and the gendered noun for "the patient". Checked on the note's own words only — every
# marked value is masked first, because a relative's relationship ("Mother"), the
# clinician's inflected title ("Oberärztin") and a drug name (阿托伐他汀 contains 他) are
# not references to the patient.
GENDERED_PATIENT_WORDS: dict[str, re.Pattern[str]] = {
    "en_US": re.compile(r"\b(he|she|him|his|her|hers|himself|herself|mr|mrs|ms|miss|sir|madam)\b", re.IGNORECASE),
    "pt_BR": re.compile(r"\b(ele|ela|dele|dela|nele|nela|o paciente|a paciente|sr|sra|srta|senhor|senhora)\b", re.IGNORECASE),
    "es_ES": re.compile(r"\b(él|ella|el paciente|la paciente|del paciente|al paciente|sr|sra|srta|señor|señora|don|doña)\b", re.IGNORECASE),
    "fr_FR": re.compile(r"\b(il|elle|lui|le patient|la patiente|du patient|au patient|mme|mlle|monsieur|madame|mademoiselle)\b|\bM\.\s", re.IGNORECASE),
    "de_DE": re.compile(r"\b(er|sie|ihm|ihn|ihr|ihre|ihrer|ihrem|ihren|sein|seine|seiner|seinem|seinen|herr|herrn|frau|der patient|die patientin|des patienten|der patientin)\b", re.IGNORECASE),
    "zh_CN": re.compile(r"他|她|先生|女士|小姐|男士"),
}


def _note_words(note: dict[str, Any]) -> str:
    """The note's text with every marked value blanked out, leaving only its own words."""
    text = note["text"]
    for span in reversed(note["spans"]):
        text = text[: span["start"]] + " " + text[span["end"] :]
    return text


def _person_names(locale: str) -> tuple[set[str], set[str]]:
    person = next(provider for provider in Faker(locale).providers if "person" in type(provider).__module__)
    female, male = set(person.first_names_female), set(person.first_names_male)
    return female - male, male - female


class TestNotesAboutAnXPatient:
    """The opt-in third sex in a note: no gendered reference to the patient, in any locale.

    No template refers to the patient by pronoun; the only part of a note that varies by
    sex is `patient_references`, which for `'x'` holds name forms without an honorific
    (and the established "Mx" in English, "患者" in Chinese, the epicene "Paciente" in
    Portuguese and Spanish). The padding lines are written without gendered agreement,
    and are exercised here too.
    """

    def test_every_locale_defines_x_references_with_no_honorific_but_mx(self) -> None:
        for locale in SUPPORTED_LOCALES:
            references = _language(locale)["patient_references"]["x"]
            assert references and any("given" in template_fields(reference) for reference in references), locale
            for reference in references:
                words = reference.replace("{given}", " ").replace("{family}", " ")
                assert not GENDERED_PATIENT_WORDS[locale].search(words), (locale, reference)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    @pytest.mark.parametrize("min_words", [None, 400])
    def test_no_gendered_word_refers_to_an_x_patient(self, locale: str, min_words: int | None) -> None:
        fake = _fake(locale, seed=808)
        provider = _provider(fake)
        female_only, male_only = _person_names(locale)
        given_names: set[str] = set()
        for _ in range(120):
            record = fake.patient_record(sex="x", reference_date=REFERENCE_DATE)
            note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE, min_words=min_words)
            _check_spans(note)
            if min_words is None:
                _check_against_record(locale, note, provider)
            leak = GENDERED_PATIENT_WORDS[locale].search(_note_words(note))
            assert leak is None, f"{locale}: {leak and leak.group(0)!r} in a note about an x patient:\n{note['text']}"
            given_names.update(_values(note, "patient_given_name"))
        assert given_names & female_only and given_names & male_only, f"{locale}: an x patient's given name comes from either list"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_childs_note_about_an_x_patient_uses_the_name(self, locale: str) -> None:
        fake = _fake(locale, seed=17)
        croup = next(name for name, data in _provider(fake).disease_correlations.items() if data["icd10"] == "J05.0")
        for _ in range(30):
            patient = fake.patient(disease=croup, sex="x", reference_date=REFERENCE_DATE)
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, min_words=150)
            _check_spans(note)
            assert _values(note, "patient_given_name")
            assert GENDERED_PATIENT_WORDS[locale].search(_note_words(note)) is None, note["text"]

    def test_english_uses_mx_and_the_name(self) -> None:
        fake = _fake("en_US", seed=3)
        openings: set[str] = set()
        for _ in range(200):
            note = fake.clinical_note(patient=fake.patient_record(sex="x", reference_date=REFERENCE_DATE), reference_date=REFERENCE_DATE)
            openings.update(line.split(" ")[0] for line in note["text"].splitlines()[3:4])
        assert "Mx" in openings

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_the_note_can_generate_its_own_x_patient(self, locale: str) -> None:
        fake = _fake(locale, seed=21)
        for sex in ("x", "X"):
            note = fake.clinical_note(reference_date=REFERENCE_DATE, sex=sex)
            assert note["patient"]["sex"] == "x"
            _check_spans(note)
            _check_against_record(locale, note, _provider(fake))

    def test_the_default_note_never_has_an_x_patient(self) -> None:
        fake = _fake("en_US", seed=22)
        assert {fake.clinical_note(reference_date=REFERENCE_DATE)["patient"]["sex"] for _ in range(300)} == {"female", "male"}

    def test_sex_with_a_patient_raises(self) -> None:
        fake = _fake("en_US", seed=23)
        patient = fake.patient(reference_date=REFERENCE_DATE)
        with pytest.raises(ValueError, match="sex="):
            fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, sex="x")

    def test_an_x_patient_with_a_sex_locked_condition_raises(self) -> None:
        fake = _fake("en_US", seed=24)
        for disease, other in (("Preeclampsia", "male"), ("Prostate Cancer", "female")):
            patient = fake.patient(disease=disease, reference_date=REFERENCE_DATE)
            for sex in ("x", other):
                patient["sex"] = sex  # type: ignore[typeddict-item]
                with pytest.raises(ValueError, match="only in"):
                    fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)

    def test_a_patient_with_an_unknown_sex_raises(self) -> None:
        fake = _fake("en_US", seed=25)
        patient = fake.patient(disease="Type 2 Diabetes", reference_date=REFERENCE_DATE)
        patient["sex"] = "unknown"  # type: ignore[typeddict-item]
        with pytest.raises(ValueError, match="Unknown sex"):
            fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)

    def test_an_x_note_is_reproducible_under_seed(self) -> None:
        first = _fake("de_DE", 31).clinical_note(reference_date=REFERENCE_DATE, sex="x", min_words=500)
        second = _fake("de_DE", 31).clinical_note(reference_date=REFERENCE_DATE, sex="x", min_words=500)
        assert first == second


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


# --------------------------------------------------------------------------------------
# Padding a note to a word count
# --------------------------------------------------------------------------------------

PADDING_TARGETS = [200, 1_000, 3_000]


def _is_subsequence(short: list[str], long: list[str]) -> bool:
    remaining = iter(long)
    return all(any(line == candidate for candidate in remaining) for line in short)


def _check_padded_against_record(locale: str, note: dict[str, Any], provider: HealthcareProvider) -> None:
    """Every value a padded note repeats or adds is still the record's own."""
    record = note["patient"]
    separator = _language(locale)["decimal_separator"]
    for kind in ("patient_given_name", "patient_family_name"):
        assert len(set(_values(note, kind))) == 1, "the patient's name must be one name throughout"
    assert set(_values(note, "diagnosis")) == {record["disease"]}
    assert set(_values(note, "icd10")) == {record["icd10"]}
    assert _values(note, "age") == [str(record["age"])]
    assert set(_values(note, "symptom")) <= set(record["symptoms"])

    medications = _values(note, "medication")
    assert set(medications) <= {order["medication"] for order in record["medication_orders"]}
    assert max(Counter(medications).values(), default=1) == 1, "each order is written once"

    panel = {result["analyte"]: result["value"] for result in record["lab_panel"]}
    analytes, lab_values = _values(note, "lab_analyte"), _values(note, "lab_value")
    assert len(analytes) == len(lab_values)
    for analyte, value in zip(analytes, lab_values):
        assert analyte in panel and float(value.replace(separator, ".")) == panel[analyte], (analyte, value)

    vitals = {measurement["name"]: measurement["value"] for measurement in record["vital_signs"]}
    names, vital_values = _values(note, "vital_sign"), _values(note, "vital_value")
    assert len(names) == len(vital_values)
    for name, value in zip(names, vital_values):
        assert name in vitals and float(value.replace(separator, ".")) == vitals[name], (name, value)
    assert provider.note_language is _language(locale)


def _check_padding_placement(note: dict[str, Any]) -> None:
    """History follows the presentation; observations, then results, precede the impression."""
    line_of: dict[str, list[int]] = {}
    for span in note["spans"]:
        line_of.setdefault(span["kind"], []).append(note["text"].count("\n", 0, span["start"]))
    presentation = line_of["age"][0]
    impression = line_of["icd10"][0]  # no padding line carries the code
    assert min(line_of["symptom"]) == presentation
    for kind in ("vital_sign", "lab_analyte", "medication"):
        assert all(presentation < line < impression for line in line_of.get(kind, [])), kind
    if line_of.get("vital_sign") and len(line_of.get("lab_analyte", [])) > 1:
        assert max(line_of["vital_sign"]) < max(line_of["lab_analyte"]), "observations come before the further results"


def _padded_lines(default: dict[str, Any], note: dict[str, Any]) -> dict[int, str]:
    """The lines padding added, by line number: the padded note's less the default note's."""
    base = default["text"].splitlines()
    added: dict[int, str] = {}
    for number, line in enumerate(note["text"].splitlines()):
        if base and line == base[0]:
            base.pop(0)
        else:
            added[number] = line
    assert not base, "padding adds lines and never rewrites one"
    return added


FACT_KINDS = ("symptom", "medication", "vital_sign", "lab_analyte")


def _line_facts(note: dict[str, Any]) -> list[Any]:
    """What each line says: above the impression, the facts it quotes; below it, its text.

    A symptom, order, vital sign or test reworded is still the same fact said twice; the
    plan lines below the impression may name a symptom again, so they are compared whole.
    """
    lines = note["text"].splitlines()
    impression = next(note["text"].count("\n", 0, span["start"]) for span in note["spans"] if span["kind"] == "icd10")
    facts: dict[int, set[tuple[str, str]]] = {}
    for span in note["spans"]:
        if span["kind"] in FACT_KINDS:
            facts.setdefault(note["text"].count("\n", 0, span["start"]), set()).add((span["kind"], span["value"]))
    return [frozenset(facts[number]) if number < impression and number in facts else line for number, line in enumerate(lines)]


def _repeats(default: dict[str, Any], note: dict[str, Any]) -> list[str]:
    """Padded lines that say again what the note, or padding before them, already said."""
    seen = set(_line_facts(default))
    said = _line_facts(note)
    repeated: list[str] = []
    for number, line in _padded_lines(default, note).items():
        if said[number] in seen:
            repeated.append(line)
        seen.add(said[number])
    return repeated


def _last_target_without_a_repeat(note_at: Any, default: dict[str, Any]) -> int:
    """The highest `min_words` whose note repeats no line, by bisection.

    Padding at a lower target is a prefix of padding at a higher one (the same draws,
    stopped sooner), so once a repeat appears it stays: the property is monotone.
    """
    low, high = word_count(default["text"]), 3_000
    assert _repeats(default, note_at(high)), "a 3_000-word note has run out of new lines"
    while high - low > 1:
        middle = (low + high) // 2
        if _repeats(default, note_at(middle)):
            high = middle
        else:
            low = middle
    return low


class TestWordCount:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("", 0),
            (" - . ;\n", 0),
            ("Labs - Urea 6.7 mmol/L.", 4),
            ("Mx Smith (42) - main concern: Regurgitation.", 6),
            ("Pflegefachperson, 1-0-1", 2),
            ("实验室检查：血钾 3.5 mmol/L。", 9),
            ("患者张三（42岁），因头痛就诊。", 11),
            ("ICD-10 J32.9", 2),
        ],
    )
    def test_words_are_letter_or_digit_runs_and_each_han_character(self, text: str, expected: int) -> None:
        assert word_count(text) == expected

    def test_lines_do_not_merge_across_a_newline(self) -> None:
        assert word_count("one two\nthree") == 3 == word_count("one two") + word_count("three")


class TestPaddingTemplates:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_padding_slot_is_phrased_several_ways(self, locale: str) -> None:
        templates = _language(locale)["padding_templates"]
        assert list(templates) == list(PADDING_SLOTS)
        for slot, variants in templates.items():
            assert len(variants) >= 3 and len(set(variants)) == len(variants), (locale, slot)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_padding_template_uses_exactly_what_its_slot_allows(self, locale: str) -> None:
        for slot, variants in _language(locale)["padding_templates"].items():
            required, optional = PADDING_SLOT_FIELDS[slot]
            for template in variants:
                fields = template_fields(template)
                assert required <= fields, f"{locale} {slot}: {template!r} is missing {sorted(required - fields)}"
                assert fields <= required | optional, f"{locale} {slot}: {template!r} uses {sorted(fields - required - optional)}"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_padding_template_adds_words_of_its_own(self, locale: str) -> None:
        """A line that adds no words could pad forever; the renderer refuses one, and none ships."""
        for slot, variants in _language(locale)["padding_templates"].items():
            for template in variants:
                literal = "".join(text for text, _, _, _ in Formatter().parse(template))
                assert word_count(literal) >= 1, (locale, slot, template)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_padding_template_renders_with_exact_spans(self, locale: str) -> None:
        fragments = {field: leaf("age", f"<{field}>") for required, optional in PADDING_SLOT_FIELDS.values() for field in required | optional}
        for slot, variants in _language(locale)["padding_templates"].items():
            for template in variants:
                rendered = render(template, fragments)
                for _, start, end, value in rendered.spans:
                    assert rendered.text[start:end] == value, (locale, slot, template)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_the_vital_line_layout_uses_exactly_its_fields(self, locale: str) -> None:
        assert template_fields(_language(locale)["vital_line"]) == LINE_FIELDS["vital_line"]

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_every_vital_sign_unit_is_written_the_locales_way(self, locale: str) -> None:
        units = _language(locale)["vital_units"]
        assert set(units) == {definition["unit"] for definition in VITAL_DEFINITIONS.values()}
        assert all(word.strip() == word and word for word in units.values())

    @pytest.mark.parametrize("locale", NON_ENGLISH_LOCALES)
    def test_padding_templates_are_actually_translated(self, locale: str) -> None:
        base = _language("en_US")["padding_templates"]
        copied = [slot for slot, variants in _language(locale)["padding_templates"].items() if set(variants) & set(base[slot])]
        assert not copied, f"{locale} looks copied from English: {copied}"

    def test_padding_slots_are_not_note_slots(self) -> None:
        assert not set(PADDING_SLOTS) & set(NOTE_SLOTS)
        assert set(PADDING_SLOT_FIELDS) == set(PADDING_SLOTS)


class TestNotePadding:
    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    @pytest.mark.parametrize("min_words", [None, 0, 1, 20])
    def test_no_padding_or_a_target_below_the_natural_length_changes_nothing(self, locale: str, min_words: int | None) -> None:
        default = _fake(locale, seed=40).clinical_note(reference_date=REFERENCE_DATE)
        assert word_count(default["text"]) > 20
        assert _fake(locale, seed=40).clinical_note(reference_date=REFERENCE_DATE, min_words=min_words) == default

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    @pytest.mark.parametrize("min_words", PADDING_TARGETS)
    def test_a_padded_note_reaches_the_target_and_still_agrees_with_its_record(self, locale: str, min_words: int) -> None:
        for seed in (41, 42, 43):
            default = _fake(locale, seed=seed).clinical_note(reference_date=REFERENCE_DATE)
            fake = _fake(locale, seed=seed)
            note = fake.clinical_note(reference_date=REFERENCE_DATE, min_words=min_words)
            words = word_count(note["text"])
            assert min_words <= words < min_words + 60, f"{locale}: {words} words for a target of {min_words}"
            _check_spans(note)
            _check_padded_against_record(locale, note, _provider(fake))
            assert note["patient"] == default["patient"]
            assert _is_subsequence(default["text"].splitlines(), note["text"].splitlines()), "padding adds lines and never rewrites one"
            assert note["text"].splitlines()[0] == default["text"].splitlines()[0]
            assert note["text"].splitlines()[-1] == default["text"].splitlines()[-1], "the signature stays last"
            _check_padding_placement(note)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_padding_draws_on_every_kind_of_line(self, locale: str) -> None:
        fake = _fake(locale, seed=44)
        kinds: Counter[str] = Counter()
        for _ in range(5):
            note = fake.clinical_note(reference_date=REFERENCE_DATE, min_words=1_000)
            kinds.update(span["kind"] for span in note["spans"])
        for kind in ("symptom", "vital_sign", "vital_value", "lab_analyte", "diagnosis"):
            assert kinds[kind] >= 5, (locale, kind)
        assert kinds["patient_given_name"] + kinds["patient_family_name"] > 10, "padding refers to the patient as the note does"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_bare_patients_padded_note_never_contradicts_itself(self, locale: str) -> None:
        fake = _fake(locale, seed=45)
        provider = _provider(fake)
        interventions = set(provider.non_drug_interventions)
        for _ in range(40):
            patient = fake.patient(reference_date=REFERENCE_DATE)
            if patient["age"] < ADULT_AGE_RANGE[0]:
                continue
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, min_words=600)
            _check_spans(note)
            assert note["patient"] is patient and word_count(note["text"]) >= 600
            assert set(_values(note, "symptom")) <= set(patient["symptoms"])
            assert set(_values(note, "diagnosis")) == {patient["disease"]}
            medications = _values(note, "medication")
            assert set(medications) <= set(patient["medications"]) - interventions
            assert max(Counter(medications).values(), default=1) == 1
            for kind_name, kind_value in (("lab_analyte", "lab_value"), ("vital_sign", "vital_value")):
                pairs = set(zip(_values(note, kind_name), _values(note, kind_value)))
                assert len(pairs) == len({name for name, _ in pairs}), f"{locale}: one measurement written with two values: {sorted(pairs)}"

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_a_childs_padded_note_quotes_no_adult_data(self, locale: str) -> None:
        fake = _fake(locale, seed=46)
        croup = next(name for name, data in _provider(fake).disease_correlations.items() if data["icd10"] == "J05.0")
        for _ in range(20):
            patient = fake.patient(disease=croup, reference_date=REFERENCE_DATE)
            note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, min_words=500)
            _check_spans(note)
            assert word_count(note["text"]) >= 500
            kinds = Counter(span["kind"] for span in note["spans"])
            for kind in ("alcohol_category", "medication", "lab_analyte", "lab_value", "assessment_score", "vital_sign", "vital_value"):
                assert kinds[kind] == 0, (locale, kind, note["text"])

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    @pytest.mark.parametrize("sex", [None, "x"])
    def test_no_line_repeats_until_every_section_has_used_up_its_new_lines(self, locale: str, sex: str | None) -> None:
        """Round robin over the sections, new lines first: a repeat means nothing new is left.

        The highest target with no repeated line is found per note; one line more must
        then be a repeat, so by then every symptom, order, vital sign, other lab result
        and plan phrasing has been written, and below it nothing has been written twice.
        """
        language = _language(locale)
        phrasings = len(language["padding_templates"]["plan"]) + len(language["padding_templates"]["follow_up"])
        for seed in (60, 61, 62, 63):

            def note_at(min_words: int | None, seed: int = seed) -> dict[str, Any]:
                return _fake(locale, seed=seed).clinical_note(reference_date=REFERENCE_DATE, sex=sex, min_words=min_words)

            default = note_at(None)
            record = default["patient"]
            last = _last_target_without_a_repeat(note_at, default)
            assert last - word_count(default["text"]) >= 50, f"{locale} seed {seed}: only {last} words before a repeat"
            for min_words in (word_count(default["text"]) + 1, (word_count(default["text"]) + last) // 2, last):
                assert _repeats(default, note_at(min_words)) == [], (locale, seed, min_words)

            note = note_at(last)
            assert set(_values(note, "symptom")) == set(record["symptoms"]), (locale, seed, "symptoms")
            impression = next(note["text"].count("\n", 0, span["start"]) for span in note["spans"] if span["kind"] == "icd10")
            plan_lines = [line for number, line in _padded_lines(default, note).items() if number > impression]
            assert len(plan_lines) == phrasings, f"{locale} seed {seed}: every plan and follow-up phrasing once, got {plan_lines}"
            if record["age"] >= ADULT_AGE_RANGE[0]:
                assert set(_values(note, "medication")) == {order["medication"] for order in record["medication_orders"]}, (locale, seed)
                assert set(_values(note, "vital_sign")) == {measurement["name"] for measurement in record["vital_signs"]}, (locale, seed)
                assert set(_values(note, "lab_analyte")) == {result["analyte"] for result in record["lab_panel"]}, (locale, seed)

    @pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
    def test_padding_never_quotes_the_notes_own_lab_test_again(self, locale: str) -> None:
        """A further result is another test; the one the note already quoted stays quoted once."""
        checked = 0
        for seed in range(70, 76):
            for bare in (False, True):
                fake = _fake(locale, seed=seed)
                patient = fake.patient(reference_date=REFERENCE_DATE) if bare else fake.patient_record(reference_date=REFERENCE_DATE)
                state = fake.random.getstate()
                default = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE)
                fake.random.setstate(state)
                note = fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, min_words=3_000)
                quoted = _values(default, "lab_analyte")
                if not quoted:
                    continue
                checked += 1
                analytes = Counter(_values(note, "lab_analyte"))
                assert analytes[quoted[0]] == 1, f"{locale} seed {seed}: {quoted[0]} quoted {analytes[quoted[0]]} times"
                assert len(analytes) > 1 or bare, "a record's other results are padded in"
        assert checked >= 6

    def test_padding_is_reproducible_under_seed(self) -> None:
        first = _fake("zh_CN", 47).clinical_note(reference_date=REFERENCE_DATE, min_words=1_000)
        assert first == _fake("zh_CN", 47).clinical_note(reference_date=REFERENCE_DATE, min_words=1_000)
        assert first["text"] != _fake("zh_CN", 48).clinical_note(reference_date=REFERENCE_DATE, min_words=1_000)["text"]

    def test_a_record_passed_in_is_padded_and_returned_unchanged(self) -> None:
        fake = _fake("es_ES", seed=49)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        snapshot = repr(record)
        note = fake.clinical_note(patient=record, reference_date=REFERENCE_DATE, min_words=800)
        assert note["patient"] is record and repr(record) == snapshot
        _check_padded_against_record("es_ES", note, _provider(fake))

    @pytest.mark.parametrize(("label_locale", "key", "message"), [("en_US", "heart_rate", "not a label this locale uses"), ("fr_FR", "sodium", "not a vital-sign label")])
    def test_a_vital_sign_label_of_another_language_or_kind_raises(self, label_locale: str, key: str, message: str) -> None:
        fake = _fake("fr_FR", seed=51)
        record = fake.patient_record(reference_date=REFERENCE_DATE)
        label = _provider(_fake(label_locale)).clinical_labels[key]
        record["vital_signs"] = [{**measurement, "name": label} for measurement in record["vital_signs"]]
        with pytest.raises(ValueError, match=message):
            fake.clinical_note(patient=record, reference_date=REFERENCE_DATE, min_words=2_000)

    @pytest.mark.parametrize("min_words", [-1, -1_000])
    def test_a_negative_target_raises(self, min_words: int) -> None:
        with pytest.raises(ValueError, match="min_words must not be negative"):
            _fake("en_US", seed=1).clinical_note(reference_date=REFERENCE_DATE, min_words=min_words)

    @pytest.mark.parametrize("min_words", [1.5, 200.0, "200", True])
    def test_a_target_that_is_not_an_int_raises(self, min_words: Any) -> None:
        with pytest.raises(TypeError, match="min_words must be an int"):
            _fake("en_US", seed=1).clinical_note(reference_date=REFERENCE_DATE, min_words=min_words)

    def test_a_target_above_the_cap_raises(self) -> None:
        with pytest.raises(ValueError, match=f"at most {MAX_NOTE_WORDS}"):
            _fake("en_US", seed=1).clinical_note(reference_date=REFERENCE_DATE, min_words=MAX_NOTE_WORDS + 1)

    def test_a_padding_line_that_adds_no_words_raises_instead_of_looping(self) -> None:
        """The guard behind the cap: padding stops with an error, never spins."""
        fake = _fake("en_US", seed=50)
        provider = _provider(fake)
        language = dict(provider.note_language)
        # A child's note pads with these slots only (no lab, medication or vital lines).
        language["padding_templates"] = {slot: ("-", ".", "- .") for slot in PADDING_SLOTS}
        provider.note_language = language  # type: ignore[assignment]
        patient = fake.patient(disease="Croup", reference_date=REFERENCE_DATE)
        with pytest.raises(RuntimeError, match="adds no words"):
            fake.clinical_note(patient=patient, reference_date=REFERENCE_DATE, min_words=500)
