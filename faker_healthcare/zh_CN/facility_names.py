"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (zh_CN).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
8 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

No register of real facilities was searched and no gazetteer of small towns, so a
place name may be a real village somewhere; the claim is only that these facility
names are not known real facilities. TODO: check them against the national facility
register. A collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("岚川中心医院", "岚川"),
    ("岚川妇幼保健院", "岚川"),
    ("岚川市人民医院", "岚川"),
    ("岚川社区卫生服务中心", "岚川"),
    ("岚川精神卫生中心", "岚川"),
    ("杉渚中心医院", "杉渚"),
    ("杉渚妇幼保健院", "杉渚"),
    ("杉渚市人民医院", "杉渚"),
    ("杉渚社区卫生服务中心", "杉渚"),
    ("杉渚精神卫生中心", "杉渚"),
    ("松岚中心医院", "松岚"),
    ("松岚妇幼保健院", "松岚"),
    ("松岚市人民医院", "松岚"),
    ("松岚社区卫生服务中心", "松岚"),
    ("松岚精神卫生中心", "松岚"),
    ("枫澜中心医院", "枫澜"),
    ("枫澜妇幼保健院", "枫澜"),
    ("枫澜市人民医院", "枫澜"),
    ("枫澜社区卫生服务中心", "枫澜"),
    ("枫澜精神卫生中心", "枫澜"),
    ("柏汀中心医院", "柏汀"),
    ("柏汀妇幼保健院", "柏汀"),
    ("柏汀市人民医院", "柏汀"),
    ("柏汀社区卫生服务中心", "柏汀"),
    ("柏汀精神卫生中心", "柏汀"),
    ("桐泽中心医院", "桐泽"),
    ("桐泽妇幼保健院", "桐泽"),
    ("桐泽市人民医院", "桐泽"),
    ("桐泽社区卫生服务中心", "桐泽"),
    ("桐泽精神卫生中心", "桐泽"),
    ("槐溪中心医院", "槐溪"),
    ("槐溪妇幼保健院", "槐溪"),
    ("槐溪市人民医院", "槐溪"),
    ("槐溪社区卫生服务中心", "槐溪"),
    ("槐溪精神卫生中心", "槐溪"),
    ("竹汀中心医院", "竹汀"),
    ("竹汀妇幼保健院", "竹汀"),
    ("竹汀市人民医院", "竹汀"),
    ("竹汀社区卫生服务中心", "竹汀"),
    ("竹汀精神卫生中心", "竹汀"),
)
