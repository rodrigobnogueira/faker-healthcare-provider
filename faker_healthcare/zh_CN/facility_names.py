"""Screened fictional healthcare-facility names for ``healthcare_facility()`` (zh_CN).

GENERATED FILE - do not edit by hand. Regenerate with::

    python scripts/generate_facility_names.py

Each entry is (facility name, fictional place name): the place is kept so the address
``healthcare_facility()`` builds is in the same town as the name. The names cross
8 invented place names with 5 facility patterns. Every place name passed the
screens in that script (an append-only denylist, the place names Faker's address
providers ship) and was read on 2026-12-12 in an LLM reading pass for whether it is a
real town or a real facility's name.

On 2026-12-12 the place names were also searched in OpenStreetMap for this country,
and the English ones in the NHS Organisation Data Service; names found as real
settlements were dropped. Other national facility registers were not searched. A
collision report is welcome and lands in FACILITY_PLACE_DENYLIST.
"""

FACILITIES: tuple[tuple[str, str], ...] = (
    ("杉渚中心医院", "杉渚"),
    ("杉渚妇幼保健院", "杉渚"),
    ("杉渚市人民医院", "杉渚"),
    ("杉渚社区卫生服务中心", "杉渚"),
    ("杉渚精神卫生中心", "杉渚"),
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
    ("柚岚中心医院", "柚岚"),
    ("柚岚妇幼保健院", "柚岚"),
    ("柚岚市人民医院", "柚岚"),
    ("柚岚社区卫生服务中心", "柚岚"),
    ("柚岚精神卫生中心", "柚岚"),
    ("桐泽中心医院", "桐泽"),
    ("桐泽妇幼保健院", "桐泽"),
    ("桐泽市人民医院", "桐泽"),
    ("桐泽社区卫生服务中心", "桐泽"),
    ("桐泽精神卫生中心", "桐泽"),
    ("檀澜中心医院", "檀澜"),
    ("檀澜妇幼保健院", "檀澜"),
    ("檀澜市人民医院", "檀澜"),
    ("檀澜社区卫生服务中心", "檀澜"),
    ("檀澜精神卫生中心", "檀澜"),
    ("竹汀中心医院", "竹汀"),
    ("竹汀妇幼保健院", "竹汀"),
    ("竹汀市人民医院", "竹汀"),
    ("竹汀社区卫生服务中心", "竹汀"),
    ("竹汀精神卫生中心", "竹汀"),
    ("苓汀中心医院", "苓汀"),
    ("苓汀妇幼保健院", "苓汀"),
    ("苓汀市人民医院", "苓汀"),
    ("苓汀社区卫生服务中心", "苓汀"),
    ("苓汀精神卫生中心", "苓汀"),
)
