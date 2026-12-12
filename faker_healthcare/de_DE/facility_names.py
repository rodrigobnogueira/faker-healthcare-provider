"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (de_DE).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
10 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

On 2026-12-12 the place names were also searched in OpenStreetMap for this country,
and the English ones in the NHS Organisation Data Service; names found as real
settlements were dropped. Other national facility registers were not searched. A
collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("Fachklinik für Psychiatrie Ahornstedt", "Ahornstedt"),
    ("Fachklinik für Psychiatrie Birkenstedt", "Birkenstedt"),
    ("Fachklinik für Psychiatrie Ebereschenfeld", "Ebereschenfeld"),
    ("Fachklinik für Psychiatrie Eschenhain", "Eschenhain"),
    ("Fachklinik für Psychiatrie Espenhagen", "Espenhagen"),
    ("Fachklinik für Psychiatrie Holunderbach", "Holunderbach"),
    ("Fachklinik für Psychiatrie Ilmenhagen", "Ilmenhagen"),
    ("Fachklinik für Psychiatrie Kiefernfelde", "Kiefernfelde"),
    ("Fachklinik für Psychiatrie Tannwalde", "Tannwalde"),
    ("Fachklinik für Psychiatrie Ulmenrode", "Ulmenrode"),
    ("Gesundheitszentrum Ahornstedt", "Ahornstedt"),
    ("Gesundheitszentrum Birkenstedt", "Birkenstedt"),
    ("Gesundheitszentrum Ebereschenfeld", "Ebereschenfeld"),
    ("Gesundheitszentrum Eschenhain", "Eschenhain"),
    ("Gesundheitszentrum Espenhagen", "Espenhagen"),
    ("Gesundheitszentrum Holunderbach", "Holunderbach"),
    ("Gesundheitszentrum Ilmenhagen", "Ilmenhagen"),
    ("Gesundheitszentrum Kiefernfelde", "Kiefernfelde"),
    ("Gesundheitszentrum Tannwalde", "Tannwalde"),
    ("Gesundheitszentrum Ulmenrode", "Ulmenrode"),
    ("Klinikum Ahornstedt", "Ahornstedt"),
    ("Klinikum Birkenstedt", "Birkenstedt"),
    ("Klinikum Ebereschenfeld", "Ebereschenfeld"),
    ("Klinikum Eschenhain", "Eschenhain"),
    ("Klinikum Espenhagen", "Espenhagen"),
    ("Klinikum Holunderbach", "Holunderbach"),
    ("Klinikum Ilmenhagen", "Ilmenhagen"),
    ("Klinikum Kiefernfelde", "Kiefernfelde"),
    ("Klinikum Tannwalde", "Tannwalde"),
    ("Klinikum Ulmenrode", "Ulmenrode"),
    ("Kreiskrankenhaus Ahornstedt", "Ahornstedt"),
    ("Kreiskrankenhaus Birkenstedt", "Birkenstedt"),
    ("Kreiskrankenhaus Ebereschenfeld", "Ebereschenfeld"),
    ("Kreiskrankenhaus Eschenhain", "Eschenhain"),
    ("Kreiskrankenhaus Espenhagen", "Espenhagen"),
    ("Kreiskrankenhaus Holunderbach", "Holunderbach"),
    ("Kreiskrankenhaus Ilmenhagen", "Ilmenhagen"),
    ("Kreiskrankenhaus Kiefernfelde", "Kiefernfelde"),
    ("Kreiskrankenhaus Tannwalde", "Tannwalde"),
    ("Kreiskrankenhaus Ulmenrode", "Ulmenrode"),
    ("Medizinisches Versorgungszentrum Ahornstedt", "Ahornstedt"),
    ("Medizinisches Versorgungszentrum Birkenstedt", "Birkenstedt"),
    ("Medizinisches Versorgungszentrum Ebereschenfeld", "Ebereschenfeld"),
    ("Medizinisches Versorgungszentrum Eschenhain", "Eschenhain"),
    ("Medizinisches Versorgungszentrum Espenhagen", "Espenhagen"),
    ("Medizinisches Versorgungszentrum Holunderbach", "Holunderbach"),
    ("Medizinisches Versorgungszentrum Ilmenhagen", "Ilmenhagen"),
    ("Medizinisches Versorgungszentrum Kiefernfelde", "Kiefernfelde"),
    ("Medizinisches Versorgungszentrum Tannwalde", "Tannwalde"),
    ("Medizinisches Versorgungszentrum Ulmenrode", "Ulmenrode"),
)
