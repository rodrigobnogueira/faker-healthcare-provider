"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (pt_BR).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
9 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

No register of real facilities was searched and no gazetteer of small towns, so a
place name may be a real village somewhere; the claim is only that these facility
names are not known real facilities. TODO: check them against the national facility
register. A collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("Centro de Atenção Psicossocial Campo Alvorecer", "Campo Alvorecer"),
    ("Centro de Atenção Psicossocial Cerro Dourado", "Cerro Dourado"),
    ("Centro de Atenção Psicossocial Lagoa Serena", "Lagoa Serena"),
    ("Centro de Atenção Psicossocial Morro Azulado", "Morro Azulado"),
    ("Centro de Atenção Psicossocial Pedra Clara", "Pedra Clara"),
    ("Centro de Atenção Psicossocial Porto Brisa", "Porto Brisa"),
    ("Centro de Atenção Psicossocial Serra do Orvalho", "Serra do Orvalho"),
    ("Centro de Atenção Psicossocial Vila Esmeraldina", "Vila Esmeraldina"),
    ("Centro de Atenção Psicossocial Várzea Mansa", "Várzea Mansa"),
    ("Hospital Municipal de Campo Alvorecer", "Campo Alvorecer"),
    ("Hospital Municipal de Cerro Dourado", "Cerro Dourado"),
    ("Hospital Municipal de Lagoa Serena", "Lagoa Serena"),
    ("Hospital Municipal de Morro Azulado", "Morro Azulado"),
    ("Hospital Municipal de Pedra Clara", "Pedra Clara"),
    ("Hospital Municipal de Porto Brisa", "Porto Brisa"),
    ("Hospital Municipal de Serra do Orvalho", "Serra do Orvalho"),
    ("Hospital Municipal de Vila Esmeraldina", "Vila Esmeraldina"),
    ("Hospital Municipal de Várzea Mansa", "Várzea Mansa"),
    ("Hospital Regional de Campo Alvorecer", "Campo Alvorecer"),
    ("Hospital Regional de Cerro Dourado", "Cerro Dourado"),
    ("Hospital Regional de Lagoa Serena", "Lagoa Serena"),
    ("Hospital Regional de Morro Azulado", "Morro Azulado"),
    ("Hospital Regional de Pedra Clara", "Pedra Clara"),
    ("Hospital Regional de Porto Brisa", "Porto Brisa"),
    ("Hospital Regional de Serra do Orvalho", "Serra do Orvalho"),
    ("Hospital Regional de Vila Esmeraldina", "Vila Esmeraldina"),
    ("Hospital Regional de Várzea Mansa", "Várzea Mansa"),
    ("Policlínica Campo Alvorecer", "Campo Alvorecer"),
    ("Policlínica Cerro Dourado", "Cerro Dourado"),
    ("Policlínica Lagoa Serena", "Lagoa Serena"),
    ("Policlínica Morro Azulado", "Morro Azulado"),
    ("Policlínica Pedra Clara", "Pedra Clara"),
    ("Policlínica Porto Brisa", "Porto Brisa"),
    ("Policlínica Serra do Orvalho", "Serra do Orvalho"),
    ("Policlínica Vila Esmeraldina", "Vila Esmeraldina"),
    ("Policlínica Várzea Mansa", "Várzea Mansa"),
    ("Unidade Básica de Saúde Campo Alvorecer", "Campo Alvorecer"),
    ("Unidade Básica de Saúde Cerro Dourado", "Cerro Dourado"),
    ("Unidade Básica de Saúde Lagoa Serena", "Lagoa Serena"),
    ("Unidade Básica de Saúde Morro Azulado", "Morro Azulado"),
    ("Unidade Básica de Saúde Pedra Clara", "Pedra Clara"),
    ("Unidade Básica de Saúde Porto Brisa", "Porto Brisa"),
    ("Unidade Básica de Saúde Serra do Orvalho", "Serra do Orvalho"),
    ("Unidade Básica de Saúde Vila Esmeraldina", "Vila Esmeraldina"),
    ("Unidade Básica de Saúde Várzea Mansa", "Várzea Mansa"),
)
