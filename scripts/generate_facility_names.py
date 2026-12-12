#!/usr/bin/env python3
"""Regenerate the screened healthcare-facility names that this package ships.

`healthcare_facility()` invents a user-visible name — "Kestrelford General Hospital",
"Klinikum Tannwalde" — and AGENTS.md's screened-set rule covers exactly that: a name a
reader could mistake for a real named place has to come from a set small enough to read,
built by a committed script, with every entry re-screened by a test. So the names are
never assembled at runtime from Faker's city provider, which in several locales returns
real cities ("Hospital General de Albacete" is a real hospital).

    reviewed fictional place names  x  facility patterns  ->  screens  ->  shipped

This script owns the screens and the rendering, and rewrites one generated module per
locale from the same inputs every time, so `--check` in CI proves the shipped tuples are
exactly what the inputs and the screens produce.

Usage:

    python scripts/generate_facility_names.py            # rewrite the generated modules
    python scripts/generate_facility_names.py --check    # fail if they are out of date
    python scripts/generate_facility_names.py --screen de_DE Tannwalde Lindenau
                                                         # screen candidate place names
                                                         # before adding them for review

What the screen is, and is not
------------------------------
Every place name is (1) not on the append-only FACILITY_PLACE_DENYLIST, (2) not a
city, province, region, department or neighbourhood name that the installed Faker ships
for any of the seven address locales below, compared case-insensitively — and for
Chinese, not contained in one or containing one — and (3) for French, starts with a
consonant, so "Centre hospitalier de {place}" never needs an elision the pattern cannot
make. Each place name was then read, on REVIEW_DATE, for whether it is a real town, a
real hospital's name, or one letter from either.

That reading was an LLM reading pass. On REVIEW_DATE every place name was then searched:

- **English:** the NHS Organisation Data Service (the ORD API's organisation-name
  search, which covers trusts, hospitals, practices and other NHS sites). No match.
- **Every locale:** OpenStreetMap through Nominatim, restricted to that country (gb, es,
  br, fr, de, cn). A place name found as a settlement of that exact name (a town,
  village, hamlet, lieu-dit, locality or residential quarter) was dropped and went into
  FACILITY_PLACE_DENYLIST. A street, stream, bus stop or business of the same name was
  not reason enough, nor a different Chinese name sharing characters.

The national facility registers other than the NHS's (the Spanish Catálogo Nacional de
Hospitales, the Brazilian CNES, the French FINESS, the German Krankenhausverzeichnis, a
Chinese registry) were not searched; OpenStreetMap maps most hospitals, but not all.
Reports of a collision are welcome and land in FACILITY_PLACE_DENYLIST.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

REVIEW_DATE = "2026-12-12"

LOCALES = ("en", "es_ES", "pt_BR", "fr_FR", "de_DE", "zh_CN")

TARGETS = {locale: REPO_ROOT / "faker_healthcare" / ("facility_names.py" if locale == "en" else f"{locale}/facility_names.py") for locale in LOCALES}

# The Faker locales whose address providers supply place names to screen against. en_GB
# and en_US both feed the English list; the rest are the five other package locales.
FAKER_PLACE_LOCALES = ("en_GB", "en_US", "es_ES", "pt_BR", "fr_FR", "de_DE", "zh_CN")

# Address-provider attributes that hold place names. Not every locale defines every one;
# fr_FR's departments are (code, name) pairs, which `faker_place_names` unpacks.
FAKER_PLACE_ATTRIBUTES = ("cities", "states", "regions", "provinces", "departments", "bairros")


# --------------------------------------------------------------------------------------
# The patterns: how a facility is named in each country. `{place}` is the fictional town.
# --------------------------------------------------------------------------------------
FACILITY_PATTERNS: dict[str, tuple[str, ...]] = {
    "en": (
        "{place} General Hospital",
        "{place} Community Hospital",
        "{place} Health Centre",
        "{place} Medical Practice",
        "{place} Mental Health Unit",
    ),
    "es_ES": (
        "Hospital General de {place}",
        "Hospital Comarcal de {place}",
        "Centro de Salud {place}",
        "Consultorio Local de {place}",
        "Centro de Salud Mental de {place}",
    ),
    "pt_BR": (
        "Hospital Municipal de {place}",
        "Hospital Regional de {place}",
        "Unidade Básica de Saúde {place}",
        "Policlínica {place}",
        "Centro de Atenção Psicossocial {place}",
    ),
    "fr_FR": (
        "Centre hospitalier de {place}",
        "Hôpital local de {place}",
        "Maison de santé de {place}",
        "Centre médico-psychologique de {place}",
        "Polyclinique de {place}",
    ),
    "de_DE": (
        "Klinikum {place}",
        "Kreiskrankenhaus {place}",
        "Medizinisches Versorgungszentrum {place}",
        "Gesundheitszentrum {place}",
        "Fachklinik für Psychiatrie {place}",
    ),
    "zh_CN": (
        "{place}市人民医院",
        "{place}妇幼保健院",
        "{place}中心医院",
        "{place}社区卫生服务中心",
        "{place}精神卫生中心",
    ),
}


# --------------------------------------------------------------------------------------
# Screen 1: place names a reader rejected.
#
# APPEND-ONLY, applied to every locale. A place name is never removed from this list,
# whatever the reason it went in: removing one would let a name a reviewer already
# rejected back into the shipped set, silently. Write the reason beside every entry; a
# test fails on an entry without one.
# --------------------------------------------------------------------------------------
FACILITY_PLACE_DENYLIST: tuple[str, ...] = (
    # 2026-12-12 reading pass: drafted, then rejected before anything shipped.
    "Fairfield",  # Fairfield General Hospital is a real NHS hospital (Bury)
    "Springfield",  # Springfield University Hospital is a real mental health hospital (London)
    "Riverside",  # a real hospital name in several countries
    "Hillcrest",  # a real hospital name in several countries
    "Oakwood",  # a real hospital name in several countries
    "Willowbrook",  # real places; Willowbrook State School was a real institution
    "Ashbrook",  # a common real place and estate name in the UK and the US
    "Valdemora",  # a real village (León)
    "Montefrío",  # a real municipality (Granada)
    "Fresnedilla",  # a real municipality (Ávila)
    "Villaverde",  # a real district of Madrid, with health centres of that name
    "Lumiar",  # a real district (Nova Friburgo, RJ) and parish (Lisbon)
    "Barra Mansa",  # a real municipality (Rio de Janeiro state)
    "Rio Cristalino",  # a real river and localities (Mato Grosso)
    "Bela Vista",  # real municipalities and neighbourhoods across Brazil
    "Clairmarais",  # a real commune (Pas-de-Calais)
    "Bellerive",  # Bellerive-sur-Allier is a real commune
    "Courmelles",  # a real commune (Aisne)
    "Vaubecourt",  # a real commune (Meuse)
    "Fichtenau",  # a real municipality (Baden-Württemberg)
    "Falkenried",  # a real Hamburg locality
    "Espenkamp",  # one letter from Espelkamp, a real town (North Rhine-Westphalia)
    "Lindenau",  # a real district of Leipzig
    "Wacholderheide",  # a habitat and nature-reserve name, not a plausible town
    "栖霞",  # a real district (Nanjing) and city (Shandong)
    "云溪",  # a real district (Yueyang, Hunan)
    "清澜",  # a real town (Wenchang, Hainan)
    "松江",  # a real district (Shanghai)
    # 2026-12-12 register and gazetteer search: shipped names found as real settlements.
    "Valdeoliva",  # real hamlets and localities (Madrid, Guadalajara, Zaragoza, Huelva)
    "Fontclair",  # a real hamlet (Tence, Haute-Loire)
    "Montaurel",  # a real lieu-dit (Compolibat, Aveyron)
    "Tournelune",  # a real lieu-dit and stream (Sonzay, Indre-et-Loire)
    "Ventaurel",  # a real lieu-dit (Saint-Daunès, Lot)
    "Erlenbrück",  # Erlenbruck is a real hamlet (Hinterzarten, Baden-Württemberg)
    "Lärchental",  # a real residential quarter (Flöha, Saxony)
    "Moosbrunnen",  # a real locality (Straubenhardt, Baden-Württemberg)
    "松岚",  # a real locality (Laishan, Yantai, Shandong)
    "岚川",  # a real village (Yuexi, Anqing, Anhui)
    "槐溪",  # a real village (Yuanzhou, Yichun, Jiangxi)
    "Corbelune",  # a candidate replacement; a real locality (Loiret)
)


# --------------------------------------------------------------------------------------
# The review record: invented place names, read on REVIEW_DATE, per locale. Adding one
# means screening it (`--screen`), reading it, and appending it here.
# --------------------------------------------------------------------------------------
REVIEWED_PLACES: dict[str, tuple[str, ...]] = {
    "en": (
        "Brackenmere",
        "Dunmarrow",
        "Elderwyke",
        "Fernhallow",
        "Kestrelford",
        "Merriton",
        "Oakhallow",
        "Quillbridge",
        "Rookstead",
        "Sallowfield",
        "Thistlecombe",
        "Wrenmouth",
    ),
    "es_ES": (
        "Alcorsilla",
        "Castrolumbre",
        "Monteaurora",
        "Navaclara",
        "Peñaserena",
        "Riolargo",
        "Robledalba",
        "Sotoalbar",
        "Torrealisa",
        "Villacendra",
    ),
    "pt_BR": (
        "Campo Alvorecer",
        "Cerro Dourado",
        "Lagoa Serena",
        "Morro Azulado",
        "Pedra Clara",
        "Porto Brisa",
        "Serra do Orvalho",
        "Vila Esmeraldina",
        "Várzea Mansa",
    ),
    "fr_FR": (
        "Brivaudel",
        "Brumesson",
        "Castelbrune",
        "Clairbussac",
        "Galmerac",
        "Pradelune",
        "Rochefleur",
        "Sauvelieu",
        "Sermonval",
        "Valmorin",
    ),
    "de_DE": (
        "Ahornstedt",
        "Birkenstedt",
        "Ebereschenfeld",
        "Eschenhain",
        "Espenhagen",
        "Holunderbach",
        "Ilmenhagen",
        "Kiefernfelde",
        "Tannwalde",
        "Ulmenrode",
    ),
    "zh_CN": (
        "桐泽",
        "柏汀",
        "枫澜",
        "竹汀",
        "杉渚",
        "苓汀",
        "檀澜",
        "柚岚",
    ),
}

FRENCH_ELIDING_INITIALS = tuple("AEIOUYHÂÊÎÔÛÉÈËÏÜaeiouyhâêîôûéèëïü")


def _is_cjk(text: str) -> bool:
    return any("一" <= char <= "鿿" for char in text)


def faker_place_names() -> set[str]:
    """Every place name Faker's address providers ship for FAKER_PLACE_LOCALES, casefolded.

    Read from the installed Faker, so a Faker upgrade that adds a city matching a shipped
    place name fails the screen — which is the screen working, and is fixed by adding the
    place to FACILITY_PLACE_DENYLIST, never by pinning Faker.
    """
    from faker import Faker

    names: set[str] = set()
    for locale in FAKER_PLACE_LOCALES:
        provider = Faker(locale).provider("faker.providers.address")
        for attribute in FAKER_PLACE_ATTRIBUTES:
            values = getattr(provider, attribute, None)
            if not values:
                continue
            for value in values.values() if isinstance(values, dict) else values:
                parts = value if isinstance(value, (tuple, list)) else (value,)
                names.update(part.casefold() for part in parts if isinstance(part, str) and not part.isdigit())
    return names


def screen(locale: str, place: str, faker_places: set[str]) -> list[str]:
    """Return the reasons a place name must not ship in `locale`, or an empty list."""
    reasons: list[str] = []
    folded = place.casefold()
    if folded in {denied.casefold() for denied in FACILITY_PLACE_DENYLIST}:
        reasons.append("listed in FACILITY_PLACE_DENYLIST")
    if folded in faker_places:
        reasons.append("is a place name Faker's address provider ships")
    elif _is_cjk(place):
        hits = sorted(name for name in faker_places if _is_cjk(name) and (place in name or name in place))
        if hits:
            reasons.append(f"overlaps a Chinese place name Faker ships: {', '.join(hits)}")
    if locale == "fr_FR" and place.startswith(FRENCH_ELIDING_INITIALS):
        reasons.append("starts with a vowel or h, so 'de {place}' would need an elision")
    if not place.strip() or place != place.strip():
        reasons.append("is empty or carries surrounding whitespace")
    return reasons


def build(locale: str, faker_places: set[str] | None = None) -> list[tuple[str, str]]:
    """The shipped (facility name, place name) pairs for a locale, sorted by name."""
    faker_places = faker_place_names() if faker_places is None else faker_places
    pairs: set[tuple[str, str]] = set()
    for place in REVIEWED_PLACES[locale]:
        reasons = screen(locale, place, faker_places)
        if reasons:
            print(f"dropping {locale} {place}: {'; '.join(reasons)}", file=sys.stderr)
            continue
        pairs.update((pattern.format(place=place), place) for pattern in FACILITY_PATTERNS[locale])
    return sorted(pairs)


def render(locale: str, pairs: list[tuple[str, str]]) -> str:
    """Render a generated module. Formatted the way `ruff format` leaves it."""
    places = len({place for _, place in pairs})
    doc = (
        f"Screened fictional healthcare-facility names for ``healthcare_facility()`` ({locale}).\n\n"
        "GENERATED FILE - do not edit by hand. Regenerate with::\n\n"
        "    python scripts/generate_facility_names.py\n\n"
        "Each entry is (facility name, fictional place name): the place is kept so the address\n"
        "``healthcare_facility()`` builds is in the same town as the name. The names cross\n"
        f"{places} invented place names with {len(FACILITY_PATTERNS[locale])} facility patterns. Every place name passed the\n"
        "screens in that script (an append-only denylist, the place names Faker's address\n"
        f"providers ship) and was read on {REVIEW_DATE} in an LLM reading pass for whether it is a\n"
        "real town or a real facility's name.\n\n"
        f"On {REVIEW_DATE} the place names were also searched in OpenStreetMap for this country,\n"
        "and the English ones in the NHS Organisation Data Service; names found as real\n"
        "settlements were dropped. Other national facility registers were not searched. A\n"
        "collision report is welcome and lands in FACILITY_PLACE_DENYLIST.\n"
    )
    body = "".join(f'    ("{name}", "{place}"),\n' for name, place in pairs)
    return f'"""{doc}"""\n\nFACILITIES: tuple[tuple[str, str], ...] = (\n{body})\n'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail if the generated modules are out of date")
    parser.add_argument("--screen", nargs="+", metavar=("LOCALE", "PLACE"), help="screen candidate place names for a locale")
    args = parser.parse_args(argv)

    faker_places = faker_place_names()

    if args.screen:
        locale, *candidates = args.screen
        if locale not in LOCALES:
            parser.error(f"unknown locale {locale!r}; expected one of {', '.join(LOCALES)}")
        for place in candidates:
            reasons = screen(locale, place, faker_places)
            print(f"{place}: {'; '.join(reasons) if reasons else 'passes the automated screens (now read it)'}")
        return 0

    outputs = {}
    for locale in LOCALES:
        pairs = build(locale, faker_places)
        outputs[TARGETS[locale]] = (render(locale, pairs), len(pairs))

    stale = [path for path, (content, _) in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != content]
    if args.check:
        for path in stale:
            print(f"out of date: {path.relative_to(REPO_ROOT)}", file=sys.stderr)
        if stale:
            print("run: python scripts/generate_facility_names.py", file=sys.stderr)
        return 1 if stale else 0

    for path, (content, count) in outputs.items():
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(REPO_ROOT)} ({count} names)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
