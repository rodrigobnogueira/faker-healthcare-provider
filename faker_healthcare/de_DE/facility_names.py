"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (de_DE).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
10 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

No register of real facilities was searched and no gazetteer of small towns, so a
place name may be a real village somewhere; the claim is only that these facility
names are not known real facilities. TODO: check them against the national facility
register. A collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("Fachklinik für Psychiatrie Ahornstedt", "Ahornstedt"),
    ("Fachklinik für Psychiatrie Birkenstedt", "Birkenstedt"),
    ("Fachklinik für Psychiatrie Erlenbrück", "Erlenbrück"),
    ("Fachklinik für Psychiatrie Eschenhain", "Eschenhain"),
    ("Fachklinik für Psychiatrie Holunderbach", "Holunderbach"),
    ("Fachklinik für Psychiatrie Kiefernfelde", "Kiefernfelde"),
    ("Fachklinik für Psychiatrie Lärchental", "Lärchental"),
    ("Fachklinik für Psychiatrie Moosbrunnen", "Moosbrunnen"),
    ("Fachklinik für Psychiatrie Tannwalde", "Tannwalde"),
    ("Fachklinik für Psychiatrie Ulmenrode", "Ulmenrode"),
    ("Gesundheitszentrum Ahornstedt", "Ahornstedt"),
    ("Gesundheitszentrum Birkenstedt", "Birkenstedt"),
    ("Gesundheitszentrum Erlenbrück", "Erlenbrück"),
    ("Gesundheitszentrum Eschenhain", "Eschenhain"),
    ("Gesundheitszentrum Holunderbach", "Holunderbach"),
    ("Gesundheitszentrum Kiefernfelde", "Kiefernfelde"),
    ("Gesundheitszentrum Lärchental", "Lärchental"),
    ("Gesundheitszentrum Moosbrunnen", "Moosbrunnen"),
    ("Gesundheitszentrum Tannwalde", "Tannwalde"),
    ("Gesundheitszentrum Ulmenrode", "Ulmenrode"),
    ("Klinikum Ahornstedt", "Ahornstedt"),
    ("Klinikum Birkenstedt", "Birkenstedt"),
    ("Klinikum Erlenbrück", "Erlenbrück"),
    ("Klinikum Eschenhain", "Eschenhain"),
    ("Klinikum Holunderbach", "Holunderbach"),
    ("Klinikum Kiefernfelde", "Kiefernfelde"),
    ("Klinikum Lärchental", "Lärchental"),
    ("Klinikum Moosbrunnen", "Moosbrunnen"),
    ("Klinikum Tannwalde", "Tannwalde"),
    ("Klinikum Ulmenrode", "Ulmenrode"),
    ("Kreiskrankenhaus Ahornstedt", "Ahornstedt"),
    ("Kreiskrankenhaus Birkenstedt", "Birkenstedt"),
    ("Kreiskrankenhaus Erlenbrück", "Erlenbrück"),
    ("Kreiskrankenhaus Eschenhain", "Eschenhain"),
    ("Kreiskrankenhaus Holunderbach", "Holunderbach"),
    ("Kreiskrankenhaus Kiefernfelde", "Kiefernfelde"),
    ("Kreiskrankenhaus Lärchental", "Lärchental"),
    ("Kreiskrankenhaus Moosbrunnen", "Moosbrunnen"),
    ("Kreiskrankenhaus Tannwalde", "Tannwalde"),
    ("Kreiskrankenhaus Ulmenrode", "Ulmenrode"),
    ("Medizinisches Versorgungszentrum Ahornstedt", "Ahornstedt"),
    ("Medizinisches Versorgungszentrum Birkenstedt", "Birkenstedt"),
    ("Medizinisches Versorgungszentrum Erlenbrück", "Erlenbrück"),
    ("Medizinisches Versorgungszentrum Eschenhain", "Eschenhain"),
    ("Medizinisches Versorgungszentrum Holunderbach", "Holunderbach"),
    ("Medizinisches Versorgungszentrum Kiefernfelde", "Kiefernfelde"),
    ("Medizinisches Versorgungszentrum Lärchental", "Lärchental"),
    ("Medizinisches Versorgungszentrum Moosbrunnen", "Moosbrunnen"),
    ("Medizinisches Versorgungszentrum Tannwalde", "Tannwalde"),
    ("Medizinisches Versorgungszentrum Ulmenrode", "Ulmenrode"),
)
