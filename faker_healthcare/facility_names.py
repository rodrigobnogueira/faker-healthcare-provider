"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (en).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
12 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

No register of real facilities was searched and no gazetteer of small towns, so a
place name may be a real village somewhere; the claim is only that these facility
names are not known real facilities. TODO: check them against the national facility
register. A collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("Brackenmere Community Hospital", "Brackenmere"),
    ("Brackenmere General Hospital", "Brackenmere"),
    ("Brackenmere Health Centre", "Brackenmere"),
    ("Brackenmere Medical Practice", "Brackenmere"),
    ("Brackenmere Mental Health Unit", "Brackenmere"),
    ("Dunmarrow Community Hospital", "Dunmarrow"),
    ("Dunmarrow General Hospital", "Dunmarrow"),
    ("Dunmarrow Health Centre", "Dunmarrow"),
    ("Dunmarrow Medical Practice", "Dunmarrow"),
    ("Dunmarrow Mental Health Unit", "Dunmarrow"),
    ("Elderwyke Community Hospital", "Elderwyke"),
    ("Elderwyke General Hospital", "Elderwyke"),
    ("Elderwyke Health Centre", "Elderwyke"),
    ("Elderwyke Medical Practice", "Elderwyke"),
    ("Elderwyke Mental Health Unit", "Elderwyke"),
    ("Fernhallow Community Hospital", "Fernhallow"),
    ("Fernhallow General Hospital", "Fernhallow"),
    ("Fernhallow Health Centre", "Fernhallow"),
    ("Fernhallow Medical Practice", "Fernhallow"),
    ("Fernhallow Mental Health Unit", "Fernhallow"),
    ("Kestrelford Community Hospital", "Kestrelford"),
    ("Kestrelford General Hospital", "Kestrelford"),
    ("Kestrelford Health Centre", "Kestrelford"),
    ("Kestrelford Medical Practice", "Kestrelford"),
    ("Kestrelford Mental Health Unit", "Kestrelford"),
    ("Merriton Community Hospital", "Merriton"),
    ("Merriton General Hospital", "Merriton"),
    ("Merriton Health Centre", "Merriton"),
    ("Merriton Medical Practice", "Merriton"),
    ("Merriton Mental Health Unit", "Merriton"),
    ("Oakhallow Community Hospital", "Oakhallow"),
    ("Oakhallow General Hospital", "Oakhallow"),
    ("Oakhallow Health Centre", "Oakhallow"),
    ("Oakhallow Medical Practice", "Oakhallow"),
    ("Oakhallow Mental Health Unit", "Oakhallow"),
    ("Quillbridge Community Hospital", "Quillbridge"),
    ("Quillbridge General Hospital", "Quillbridge"),
    ("Quillbridge Health Centre", "Quillbridge"),
    ("Quillbridge Medical Practice", "Quillbridge"),
    ("Quillbridge Mental Health Unit", "Quillbridge"),
    ("Rookstead Community Hospital", "Rookstead"),
    ("Rookstead General Hospital", "Rookstead"),
    ("Rookstead Health Centre", "Rookstead"),
    ("Rookstead Medical Practice", "Rookstead"),
    ("Rookstead Mental Health Unit", "Rookstead"),
    ("Sallowfield Community Hospital", "Sallowfield"),
    ("Sallowfield General Hospital", "Sallowfield"),
    ("Sallowfield Health Centre", "Sallowfield"),
    ("Sallowfield Medical Practice", "Sallowfield"),
    ("Sallowfield Mental Health Unit", "Sallowfield"),
    ("Thistlecombe Community Hospital", "Thistlecombe"),
    ("Thistlecombe General Hospital", "Thistlecombe"),
    ("Thistlecombe Health Centre", "Thistlecombe"),
    ("Thistlecombe Medical Practice", "Thistlecombe"),
    ("Thistlecombe Mental Health Unit", "Thistlecombe"),
    ("Wrenmouth Community Hospital", "Wrenmouth"),
    ("Wrenmouth General Hospital", "Wrenmouth"),
    ("Wrenmouth Health Centre", "Wrenmouth"),
    ("Wrenmouth Medical Practice", "Wrenmouth"),
    ("Wrenmouth Mental Health Unit", "Wrenmouth"),
)
