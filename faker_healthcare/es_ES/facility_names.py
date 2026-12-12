"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (es_ES).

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
    ("Centro de Salud Alcorsilla", "Alcorsilla"),
    ("Centro de Salud Castrolumbre", "Castrolumbre"),
    ("Centro de Salud Mental de Alcorsilla", "Alcorsilla"),
    ("Centro de Salud Mental de Castrolumbre", "Castrolumbre"),
    ("Centro de Salud Mental de Monteaurora", "Monteaurora"),
    ("Centro de Salud Mental de Navaclara", "Navaclara"),
    ("Centro de Salud Mental de Peñaserena", "Peñaserena"),
    ("Centro de Salud Mental de Riolargo", "Riolargo"),
    ("Centro de Salud Mental de Sotoalbar", "Sotoalbar"),
    ("Centro de Salud Mental de Torrealisa", "Torrealisa"),
    ("Centro de Salud Mental de Valdeoliva", "Valdeoliva"),
    ("Centro de Salud Mental de Villacendra", "Villacendra"),
    ("Centro de Salud Monteaurora", "Monteaurora"),
    ("Centro de Salud Navaclara", "Navaclara"),
    ("Centro de Salud Peñaserena", "Peñaserena"),
    ("Centro de Salud Riolargo", "Riolargo"),
    ("Centro de Salud Sotoalbar", "Sotoalbar"),
    ("Centro de Salud Torrealisa", "Torrealisa"),
    ("Centro de Salud Valdeoliva", "Valdeoliva"),
    ("Centro de Salud Villacendra", "Villacendra"),
    ("Consultorio Local de Alcorsilla", "Alcorsilla"),
    ("Consultorio Local de Castrolumbre", "Castrolumbre"),
    ("Consultorio Local de Monteaurora", "Monteaurora"),
    ("Consultorio Local de Navaclara", "Navaclara"),
    ("Consultorio Local de Peñaserena", "Peñaserena"),
    ("Consultorio Local de Riolargo", "Riolargo"),
    ("Consultorio Local de Sotoalbar", "Sotoalbar"),
    ("Consultorio Local de Torrealisa", "Torrealisa"),
    ("Consultorio Local de Valdeoliva", "Valdeoliva"),
    ("Consultorio Local de Villacendra", "Villacendra"),
    ("Hospital Comarcal de Alcorsilla", "Alcorsilla"),
    ("Hospital Comarcal de Castrolumbre", "Castrolumbre"),
    ("Hospital Comarcal de Monteaurora", "Monteaurora"),
    ("Hospital Comarcal de Navaclara", "Navaclara"),
    ("Hospital Comarcal de Peñaserena", "Peñaserena"),
    ("Hospital Comarcal de Riolargo", "Riolargo"),
    ("Hospital Comarcal de Sotoalbar", "Sotoalbar"),
    ("Hospital Comarcal de Torrealisa", "Torrealisa"),
    ("Hospital Comarcal de Valdeoliva", "Valdeoliva"),
    ("Hospital Comarcal de Villacendra", "Villacendra"),
    ("Hospital General de Alcorsilla", "Alcorsilla"),
    ("Hospital General de Castrolumbre", "Castrolumbre"),
    ("Hospital General de Monteaurora", "Monteaurora"),
    ("Hospital General de Navaclara", "Navaclara"),
    ("Hospital General de Peñaserena", "Peñaserena"),
    ("Hospital General de Riolargo", "Riolargo"),
    ("Hospital General de Sotoalbar", "Sotoalbar"),
    ("Hospital General de Torrealisa", "Torrealisa"),
    ("Hospital General de Valdeoliva", "Valdeoliva"),
    ("Hospital General de Villacendra", "Villacendra"),
)
