import shutil
import sys
from pathlib import Path

import pytest

PACHET = Path(__file__).resolve().parents[2] / "lectia-2" / "pachet"

if str(PACHET) not in sys.path:
    sys.path.insert(0, str(PACHET))


@pytest.fixture
def folder_lucru(tmp_path, monkeypatch):
    """Copiaza pachet/ intr-un folder temporar si lucreaza acolo."""
    shutil.copytree(PACHET, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path
