import os
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT_DIR = Path(__file__).resolve().parent.parent
COMMON_DIR = ROOT_DIR / "licensing_common"

test_env = dotenv_values(Path(__file__).parent / "test.env")


def setup_django() -> None:
    # because of reasons we have to make sure the licensing_common path is set up for pytest, and settings file
    sys.path.extend([str(ROOT_DIR), str(COMMON_DIR)])
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.apps import apps

    if not apps.ready:
        django.setup()
