import shutil
import sys
from pathlib import Path

import pytest

PACHET = Path(__file__).resolve().parents[2] / "lectia-2" / "pachet"

if str(PACHET) not in sys.path:
    sys.path.insert(0, str(PACHET))


def _uita_module_lucru():
    """Scoate din cache modulele din folderul de lucru, ca testele sa nu se amestece."""
    for nume in list(sys.modules):
        if nume in ("camara", "teste") or nume.startswith("teste."):
            del sys.modules[nume]


@pytest.fixture
def folder_lucru(tmp_path, monkeypatch):
    """Copiaza pachet/ intr-un folder temporar si lucreaza acolo."""
    _uita_module_lucru()
    shutil.copytree(PACHET, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    _uita_module_lucru()
