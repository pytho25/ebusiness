"""Scrie lectia-2/pachet.zip din lectia-2/pachet/ (doar biblioteca standard, reproductibil)."""

import json
import zipfile
from pathlib import Path

RADACINA = Path(__file__).resolve().parents[1]
PACHET = RADACINA / "lectia-2" / "pachet"
ZIP = RADACINA / "lectia-2" / "pachet.zip"
CONTINUT = PACHET / "continut.json"
DATA_FIXA = (2026, 1, 1, 0, 0, 0)


def fisiere():
    """Căile fișierelor din pachet, în ordine alfabetică, fără __pycache__ și fără continut.json."""
    gasite = [
        p for p in PACHET.rglob("*")
        if p.is_file() and not {"__pycache__", ".pytest_cache"} & set(p.relative_to(PACHET).parts)
        and p.suffix != ".pyc" and p.name != ".DS_Store"
        and p != CONTINUT
    ]
    return sorted(gasite, key=lambda p: p.relative_to(PACHET).as_posix())


def scrie_continut():
    """pachet/continut.json: lista fișierelor, pentru pagina care construiește arhiva studentului.
    Nu se listează pe sine și nu intră în pachet.zip."""
    nume = [c.relative_to(PACHET).as_posix() for c in fisiere()]
    CONTINUT.write_text(json.dumps(nume, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def impacheteaza():
    scrie_continut()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for cale in fisiere():
            info = zipfile.ZipInfo(cale.relative_to(PACHET).as_posix(), DATA_FIXA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, cale.read_bytes())
    return ZIP


if __name__ == "__main__":
    print(impacheteaza())
