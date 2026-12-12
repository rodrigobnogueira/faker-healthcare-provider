import importlib.util
from pathlib import Path
from types import ModuleType


def _load_script(name: str) -> ModuleType:
    path = Path(__file__).resolve().parent.parent / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_brand_name_generator() -> ModuleType:
    """Import scripts/generate_brand_names.py, which is a script and not an installed module.

    The brand-name tests re-run the screens the script defines rather than restating
    them, so a screen can only be loosened in one place — and loosening it there also
    changes the catalogue the script regenerates, which the same tests compare against
    the committed files.
    """
    return _load_script("generate_brand_names")


def load_facility_name_generator() -> ModuleType:
    """Import scripts/generate_facility_names.py, for the same reason as the brand script:
    the facility tests re-run its screens over every shipped name instead of restating them.
    """
    return _load_script("generate_facility_names")
