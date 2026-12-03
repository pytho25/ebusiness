"""Aduce distribuția Pyodide fixată în lectia-2/assets/python/ (doar biblioteca standard).

Nucleul (modulul de încărcare, fișierul .wasm, biblioteca standard, pyodide-lock.json)
vine din arhiva pyodide-core a lansării, verificată cu suma ei SHA-256. Pachetele
pandas și matplotlib, cu toate dependențele lor din pyodide-lock.json, vin de pe
CDN-ul oficial al aceleiași lansări, fiecare verificat cu suma din fișierul de blocare.
Folderul de destinație este golit și rescris de fiecare dată.

Rulează: .venv-dev/bin/python scripts/ia_pyodide.py
"""

import hashlib
import io
import json
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

PYODIDE_VERSIUNE = "314.0.8"
SHA256_NUCLEU = "ff3e5f9d9bc8e98ff30b99515535fc24d375994f47a978c61975d653e162ca37"
ADRESA_NUCLEU = (
    "https://github.com/pyodide/pyodide/releases/download/"
    f"{PYODIDE_VERSIUNE}/pyodide-core-{PYODIDE_VERSIUNE}.tar.bz2"
)
ADRESA_PACHETE = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSIUNE}/full/"
FISIERE_NUCLEU = (
    "pyodide.mjs",
    "pyodide.asm.mjs",
    "pyodide.asm.wasm",
    "python_stdlib.zip",
    "pyodide-lock.json",
)
PACHETE = ("pandas", "matplotlib")
PYTHON_MINIM = (3, 11)

RADACINA = Path(__file__).resolve().parents[1]
DESTINATIE = RADACINA / "lectia-2" / "assets" / "python"


def sha256(date):
    return hashlib.sha256(date).hexdigest()


def inchidere(lock, pachete=PACHETE):
    """Pachetele cerute plus toate dependențele lor, după pyodide-lock.json, sortate."""
    toate = lock["packages"]
    gasite = set()
    de_vazut = list(pachete)
    while de_vazut:
        nume = de_vazut.pop()
        if nume not in gasite:
            gasite.add(nume)
            de_vazut.extend(toate[nume]["depends"])
    return sorted(gasite)


def fisiere_asteptate(lock):
    """Numele fișierelor din distribuție: nucleul, roțile pachetelor și VERSIUNE.txt."""
    roti = [lock["packages"][n]["file_name"] for n in inchidere(lock)]
    return sorted([*FISIERE_NUCLEU, *roti, "VERSIUNE.txt"])


def python_din_lock(lock):
    return tuple(int(x) for x in lock["info"]["python"].split(".")[:2])


def text_versiune(lock):
    randuri = [PYODIDE_VERSIUNE, f"Python {lock['info']['python']}"]
    randuri += [f"{n} {lock['packages'][n]['version']}" for n in inchidere(lock)]
    return "\n".join(randuri) + "\n"


def _descarca(adresa):
    with urllib.request.urlopen(adresa, timeout=300) as r:
        return r.read()


def _verifica(nume, date, asteptat):
    gasit = sha256(date)
    if gasit != asteptat:
        raise SystemExit(f"Suma SHA-256 nu se potrivește pentru {nume}: {gasit}, așteptat {asteptat}")


def ia():
    print(f"Pyodide {PYODIDE_VERSIUNE}: nucleul")
    arhiva = _descarca(ADRESA_NUCLEU)
    _verifica("pyodide-core", arhiva, SHA256_NUCLEU)
    with tarfile.open(fileobj=io.BytesIO(arhiva), mode="r:bz2") as t:
        fisiere = {n: t.extractfile(f"pyodide/{n}").read() for n in FISIERE_NUCLEU}

    lock = json.loads(fisiere["pyodide-lock.json"])
    if python_din_lock(lock) < PYTHON_MINIM:
        raise SystemExit(f"Pyodide {PYODIDE_VERSIUNE} are Python {lock['info']['python']}, prea vechi")

    for nume in inchidere(lock):
        pachet = lock["packages"][nume]
        print(f"  {pachet['file_name']}")
        date = _descarca(ADRESA_PACHETE + pachet["file_name"])
        _verifica(pachet["file_name"], date, pachet["sha256"])
        fisiere[pachet["file_name"]] = date
    fisiere["VERSIUNE.txt"] = text_versiune(lock).encode("utf-8")

    if DESTINATIE.exists():
        shutil.rmtree(DESTINATIE)
    DESTINATIE.mkdir(parents=True)
    for nume, date in fisiere.items():
        (DESTINATIE / nume).write_bytes(date)

    total = sum(len(d) for d in fisiere.values())
    print(f"{len(fisiere)} fișiere, {total / 1_000_000:.1f} MB în {DESTINATIE.relative_to(RADACINA)}")


if __name__ == "__main__":
    sys.exit(ia())
