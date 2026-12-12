"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (fr_FR).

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
    ("Centre hospitalier de Brivaudel", "Brivaudel"),
    ("Centre hospitalier de Brumesson", "Brumesson"),
    ("Centre hospitalier de Castelbrune", "Castelbrune"),
    ("Centre hospitalier de Clairbussac", "Clairbussac"),
    ("Centre hospitalier de Galmerac", "Galmerac"),
    ("Centre hospitalier de Pradelune", "Pradelune"),
    ("Centre hospitalier de Rochefleur", "Rochefleur"),
    ("Centre hospitalier de Sauvelieu", "Sauvelieu"),
    ("Centre hospitalier de Sermonval", "Sermonval"),
    ("Centre hospitalier de Valmorin", "Valmorin"),
    ("Centre médico-psychologique de Brivaudel", "Brivaudel"),
    ("Centre médico-psychologique de Brumesson", "Brumesson"),
    ("Centre médico-psychologique de Castelbrune", "Castelbrune"),
    ("Centre médico-psychologique de Clairbussac", "Clairbussac"),
    ("Centre médico-psychologique de Galmerac", "Galmerac"),
    ("Centre médico-psychologique de Pradelune", "Pradelune"),
    ("Centre médico-psychologique de Rochefleur", "Rochefleur"),
    ("Centre médico-psychologique de Sauvelieu", "Sauvelieu"),
    ("Centre médico-psychologique de Sermonval", "Sermonval"),
    ("Centre médico-psychologique de Valmorin", "Valmorin"),
    ("Hôpital local de Brivaudel", "Brivaudel"),
    ("Hôpital local de Brumesson", "Brumesson"),
    ("Hôpital local de Castelbrune", "Castelbrune"),
    ("Hôpital local de Clairbussac", "Clairbussac"),
    ("Hôpital local de Galmerac", "Galmerac"),
    ("Hôpital local de Pradelune", "Pradelune"),
    ("Hôpital local de Rochefleur", "Rochefleur"),
    ("Hôpital local de Sauvelieu", "Sauvelieu"),
    ("Hôpital local de Sermonval", "Sermonval"),
    ("Hôpital local de Valmorin", "Valmorin"),
    ("Maison de santé de Brivaudel", "Brivaudel"),
    ("Maison de santé de Brumesson", "Brumesson"),
    ("Maison de santé de Castelbrune", "Castelbrune"),
    ("Maison de santé de Clairbussac", "Clairbussac"),
    ("Maison de santé de Galmerac", "Galmerac"),
    ("Maison de santé de Pradelune", "Pradelune"),
    ("Maison de santé de Rochefleur", "Rochefleur"),
    ("Maison de santé de Sauvelieu", "Sauvelieu"),
    ("Maison de santé de Sermonval", "Sermonval"),
    ("Maison de santé de Valmorin", "Valmorin"),
    ("Polyclinique de Brivaudel", "Brivaudel"),
    ("Polyclinique de Brumesson", "Brumesson"),
    ("Polyclinique de Castelbrune", "Castelbrune"),
    ("Polyclinique de Clairbussac", "Clairbussac"),
    ("Polyclinique de Galmerac", "Galmerac"),
    ("Polyclinique de Pradelune", "Pradelune"),
    ("Polyclinique de Rochefleur", "Rochefleur"),
    ("Polyclinique de Sauvelieu", "Sauvelieu"),
    ("Polyclinique de Sermonval", "Sermonval"),
    ("Polyclinique de Valmorin", "Valmorin"),
)
