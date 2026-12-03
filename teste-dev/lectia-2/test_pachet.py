import json
import subprocess
import sys
import zipfile
from pathlib import Path

from solutii import SOLUTII, compune

RADACINA = Path(__file__).resolve().parents[2]
PACHET = RADACINA / "lectia-2" / "pachet"
ZIP = RADACINA / "lectia-2" / "pachet.zip"
SCRIPT = RADACINA / "scripts" / "impacheteaza.py"


def impacheteaza():
    subprocess.run([sys.executable, str(SCRIPT)], check=True, capture_output=True)
    return ZIP.read_bytes()


def test_arhiva_contine_exact_pachetul():
    impacheteaza()
    asteptat = sorted(
        p.relative_to(PACHET).as_posix()
        for p in PACHET.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts
        and p.suffix != ".pyc" and p.name != ".DS_Store" and p.name != "continut.json"
    )
    with zipfile.ZipFile(ZIP) as z:
        nume = z.namelist()
    assert nume == asteptat
    assert "AGENTS.md" in nume and "requirements.txt" in nume


def test_continut_json_listeaza_fisierele_pachetului_fara_sine():
    impacheteaza()
    lista = json.loads((PACHET / "continut.json").read_text(encoding="utf-8"))
    with zipfile.ZipFile(ZIP) as z:
        assert lista == z.namelist()
    assert "continut.json" not in lista
    assert "camara_sablon.py" in lista and "date/camara_saptamanal.csv" in lista


def test_arhiva_este_reproductibila():
    assert impacheteaza() == impacheteaza()


def test_agents_md_are_regulile():
    text = (PACHET / "AGENTS.md").read_text(encoding="utf-8")
    for cerut in ("camara.py", "grafice/", "_lectie.py", "teste/test_camara.py",
                  "teste/test_student.py", "docstring", "română"):
        assert cerut in text, cerut


def test_fara_liniuta_de_dialog_si_fara_adrese_externe():
    fisiere = [
        p for p in PACHET.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name != ".DS_Store"
    ]
    assert fisiere
    for p in fisiere:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        assert "\u2014" not in text and "\u2013" not in text, p
        assert "http://" not in text and "https://" not in text, p


def test_pachetul_merge_cap_coada(tmp_path):
    impacheteaza()
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(tmp_path)
    (tmp_path / "camara.py").write_text(compune(SOLUTII), encoding="utf-8")
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "teste", "-q", "-p", "no:cacheprovider"],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "jurnal.jsonl").exists()
