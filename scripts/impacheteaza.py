"""Scrie lectia-2/pachet.zip din lectia-2/pachet/ (doar biblioteca standard, reproductibil)."""

import zipfile
from pathlib import Path

RADACINA = Path(__file__).resolve().parents[1]
PACHET = RADACINA / "lectia-2" / "pachet"
ZIP = RADACINA / "lectia-2" / "pachet.zip"
DATA_FIXA = (2026, 1, 1, 0, 0, 0)


def fisiere():
    """Căile fișierelor din pachet, în ordine alfabetică, fără __pycache__."""
    gasite = [
        p for p in PACHET.rglob("*")
        if p.is_file() and "__pycache__" not in p.relative_to(PACHET).parts
        and p.suffix != ".pyc" and p.name != ".DS_Store"
    ]
    return sorted(gasite, key=lambda p: p.relative_to(PACHET).as_posix())


def impacheteaza():
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for cale in fisiere():
            info = zipfile.ZipInfo(cale.relative_to(PACHET).as_posix(), DATA_FIXA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, cale.read_bytes())
    return ZIP


if __name__ == "__main__":
    print(impacheteaza())
