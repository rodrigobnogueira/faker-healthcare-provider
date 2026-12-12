"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (fr_FR).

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
    ("Centre hospitalier de Brumesson", "Brumesson"),
    ("Centre hospitalier de Castelbrune", "Castelbrune"),
    ("Centre hospitalier de Fontclair", "Fontclair"),
    ("Centre hospitalier de Montaurel", "Montaurel"),
    ("Centre hospitalier de Pradelune", "Pradelune"),
    ("Centre hospitalier de Rochefleur", "Rochefleur"),
    ("Centre hospitalier de Sauvelieu", "Sauvelieu"),
    ("Centre hospitalier de Tournelune", "Tournelune"),
    ("Centre hospitalier de Valmorin", "Valmorin"),
    ("Centre hospitalier de Ventaurel", "Ventaurel"),
    ("Centre médico-psychologique de Brumesson", "Brumesson"),
    ("Centre médico-psychologique de Castelbrune", "Castelbrune"),
    ("Centre médico-psychologique de Fontclair", "Fontclair"),
    ("Centre médico-psychologique de Montaurel", "Montaurel"),
    ("Centre médico-psychologique de Pradelune", "Pradelune"),
    ("Centre médico-psychologique de Rochefleur", "Rochefleur"),
    ("Centre médico-psychologique de Sauvelieu", "Sauvelieu"),
    ("Centre médico-psychologique de Tournelune", "Tournelune"),
    ("Centre médico-psychologique de Valmorin", "Valmorin"),
    ("Centre médico-psychologique de Ventaurel", "Ventaurel"),
    ("Hôpital local de Brumesson", "Brumesson"),
    ("Hôpital local de Castelbrune", "Castelbrune"),
    ("Hôpital local de Fontclair", "Fontclair"),
    ("Hôpital local de Montaurel", "Montaurel"),
    ("Hôpital local de Pradelune", "Pradelune"),
    ("Hôpital local de Rochefleur", "Rochefleur"),
    ("Hôpital local de Sauvelieu", "Sauvelieu"),
    ("Hôpital local de Tournelune", "Tournelune"),
    ("Hôpital local de Valmorin", "Valmorin"),
    ("Hôpital local de Ventaurel", "Ventaurel"),
    ("Maison de santé de Brumesson", "Brumesson"),
    ("Maison de santé de Castelbrune", "Castelbrune"),
    ("Maison de santé de Fontclair", "Fontclair"),
    ("Maison de santé de Montaurel", "Montaurel"),
    ("Maison de santé de Pradelune", "Pradelune"),
    ("Maison de santé de Rochefleur", "Rochefleur"),
    ("Maison de santé de Sauvelieu", "Sauvelieu"),
    ("Maison de santé de Tournelune", "Tournelune"),
    ("Maison de santé de Valmorin", "Valmorin"),
    ("Maison de santé de Ventaurel", "Ventaurel"),
    ("Polyclinique de Brumesson", "Brumesson"),
    ("Polyclinique de Castelbrune", "Castelbrune"),
    ("Polyclinique de Fontclair", "Fontclair"),
    ("Polyclinique de Montaurel", "Montaurel"),
    ("Polyclinique de Pradelune", "Pradelune"),
    ("Polyclinique de Rochefleur", "Rochefleur"),
    ("Polyclinique de Sauvelieu", "Sauvelieu"),
    ("Polyclinique de Tournelune", "Tournelune"),
    ("Polyclinique de Valmorin", "Valmorin"),
    ("Polyclinique de Ventaurel", "Ventaurel"),
)
