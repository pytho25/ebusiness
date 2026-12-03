"""Distribuția Pyodide comisă în lectia-2/assets/python/ (fără rețea)."""

import importlib.util
import json
from pathlib import Path

RADACINA = Path(__file__).resolve().parents[2]
PYTHON = RADACINA / "lectia-2" / "assets" / "python"

_spec = importlib.util.spec_from_file_location("ia_pyodide", RADACINA / "scripts" / "ia_pyodide.py")
ia_pyodide = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ia_pyodide)


def _lock():
    return json.loads((PYTHON / "pyodide-lock.json").read_text(encoding="utf-8"))


def test_dependentele_includ_pachetele_si_numpy():
    nume = ia_pyodide.inchidere(_lock())
    for cerut in ("pandas", "matplotlib", "numpy", "python-dateutil", "pillow"):
        assert cerut in nume
    assert "scipy" not in nume


def test_distributia_are_exact_fisierele_asteptate():
    gasite = sorted(p.name for p in PYTHON.iterdir())
    assert gasite == ia_pyodide.fisiere_asteptate(_lock())


def test_rotile_au_sumele_din_lock():
    lock = _lock()
    for nume in ia_pyodide.inchidere(lock):
        pachet = lock["packages"][nume]
        date = (PYTHON / pachet["file_name"]).read_bytes()
        assert ia_pyodide.sha256(date) == pachet["sha256"], pachet["file_name"]


def test_versiunea_fixata_si_python_minim():
    lock = _lock()
    text = (PYTHON / "VERSIUNE.txt").read_text(encoding="utf-8")
    assert text == ia_pyodide.text_versiune(lock)
    assert text.splitlines()[0] == ia_pyodide.PYODIDE_VERSIUNE
    assert ia_pyodide.python_din_lock(lock) >= (3, 11)
    assert f'"{ia_pyodide.PYODIDE_VERSIUNE}"' in (PYTHON / "pyodide.mjs").read_text(encoding="utf-8")
