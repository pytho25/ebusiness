import importlib.util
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


def _modul_impacheteaza():
    spec = importlib.util.spec_from_file_location("impacheteaza_dev", SCRIPT)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def impacheteaza(tmp_path):
    """Construieste arhiva in tmp_path, fara sa scrie nimic sub lectia-2/."""
    return _modul_impacheteaza().scrie_zip(tmp_path / "pachet.zip")


def test_arhiva_contine_exact_pachetul(tmp_path):
    arhiva = impacheteaza(tmp_path)
    asteptat = sorted(
        p.relative_to(PACHET).as_posix()
        for p in PACHET.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts
        and p.suffix != ".pyc" and p.name != ".DS_Store" and p.name != "continut.json"
    )
    with zipfile.ZipFile(arhiva) as z:
        nume = z.namelist()
    assert nume == asteptat
    assert "AGENTS.md" in nume and "requirements.txt" in nume


def test_continut_json_listeaza_fisierele_pachetului_fara_sine(tmp_path):
    arhiva = impacheteaza(tmp_path)
    lista = json.loads(_modul_impacheteaza().text_continut())
    with zipfile.ZipFile(arhiva) as z:
        assert lista == z.namelist()
    assert "continut.json" not in lista
    assert "camara_sablon.py" in lista and "date/camara_saptamanal.csv" in lista


def test_arhiva_este_reproductibila(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    assert impacheteaza(tmp_path / "a").read_bytes() == impacheteaza(tmp_path / "b").read_bytes()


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
    arhiva = impacheteaza(tmp_path)
    lucru = tmp_path / "student"
    with zipfile.ZipFile(arhiva) as z:
        z.extractall(lucru)
    tmp_path = lucru
    (tmp_path / "camara.py").write_text(compune(SOLUTII), encoding="utf-8")
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "teste", "-q", "-p", "no:cacheprovider"],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    # testele nu scriu in jurnal: jurnal.html arata doar ce a chemat Pi
    assert not (tmp_path / "jurnal.jsonl").exists()


# ---------- Publicare ----------

LECTIA = RADACINA / "lectia-2"
LIMITA_MB = 80


def test_pachet_zip_este_la_zi(tmp_path):
    # Se compara continutul, nu octetii arhivei: iesirea deflate difera intre versiuni de zlib.
    modul = _modul_impacheteaza()
    proaspat = tmp_path / "pachet.zip"
    modul.scrie_zip(proaspat)
    with zipfile.ZipFile(ZIP) as z1, zipfile.ZipFile(proaspat) as z2:
        i1, i2 = z1.infolist(), z2.infolist()
        assert [i.filename for i in i1] == [i.filename for i in i2], (
            "lectia-2/pachet.zip este depasit (lista fisierelor): ruleaza scripts/impacheteaza.py"
        )
        for a, b in zip(i1, i2):
            assert a.date_time == b.date_time, a.filename
            assert a.external_attr == b.external_attr, a.filename
            assert a.compress_type == b.compress_type, a.filename
            assert z1.read(a) == z2.read(b), f"{a.filename} din pachet.zip este depasit: ruleaza scripts/impacheteaza.py"
    assert (PACHET / "continut.json").read_text(encoding="utf-8") == modul.text_continut(), (
        "lectia-2/pachet/continut.json este depasit: ruleaza scripts/impacheteaza.py"
    )


def test_folderul_publicat_nu_are_fisiere_de_dezvoltare():
    gasite = []
    # __pycache__ locale (ignorate de git, refacute de teste) nu se publica prin git: se verifica doar fisierele urmarite
    urmarite = subprocess.run(
        ["git", "ls-files", "lectia-2"], cwd=RADACINA, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    gasite += [f for f in urmarite if "__pycache__" in f or f.endswith(".pyc")]
    for p in LECTIA.rglob("*"):
        rel = p.relative_to(LECTIA)
        nume = set(rel.parts)
        if {".pytest_cache", "grafice"} & nume or any(x.startswith(".venv") for x in rel.parts):
            gasite.append(rel.as_posix())
        elif p.name in {"jurnal.jsonl", "jurnal.html", "solutii.py"}:
            gasite.append(rel.as_posix())
        elif p.name == "package.json" and rel.as_posix() != "assets/js/package.json":
            gasite.append(rel.as_posix())
    assert gasite == [], f"fisiere de dezvoltare in lectia-2/: {gasite}"
    # package.json din assets/js este cunoscut si acceptat (il cer testele node)
    assert (LECTIA / "assets" / "js" / "package.json").is_file()


def test_dimensiunea_folderului_este_raportata(raport_publicare):
    def mb(radacina):
        return sum(p.stat().st_size for p in radacina.rglob("*") if p.is_file()) / (1024 * 1024)

    total = mb(LECTIA)
    python = mb(LECTIA / "assets" / "python")
    raport = f"lectia-2: {total:.1f} MB, din care assets/python: {python:.1f} MB (limita {LIMITA_MB} MB)"
    raport_publicare.append(raport)
    print(raport)
    assert total <= LIMITA_MB, raport
    assert 20 <= python <= 60, raport


def test_publicare_md_nu_intra_in_arhiva_si_are_continutul_cerut():
    text = (LECTIA / "PUBLICARE.md").read_text(encoding="utf-8")
    for cerut in ("scripts/impacheteaza.py", "AddType application/wasm .wasm", "AddType text/javascript .mjs",
                  "curl -I", "public-main", ".cpanel.yml", "300 de secunde", "Accept-Encoding", "DEFLATE application/wasm", "node --test", "pytest"):
        assert cerut in text, cerut
    assert "\u2014" not in text and "\u2013" not in text
    with zipfile.ZipFile(ZIP) as z:
        assert not [n for n in z.namelist() if "PUBLICARE" in n]


def test_ecranul_pornire_nu_cere_activarea_mediului():
    html = (LECTIA / "index.html").read_text(encoding="utf-8")
    ecran = html[html.index('data-id="p-pornire"'):html.index('data-id="m-ghiceste"')]
    assert "Activate" not in ecran and "activate" not in ecran
    assert ".venv/bin/python -m pip install -r requirements.txt" in ecran
    assert ".venv\\\\Scripts\\\\python.exe -m pip install -r requirements.txt" in ecran
    assert "3.11" in ecran and "python3 --version" in ecran and "py --version" in ecran
    # aceleasi comenzi ca in pachet
    citeste = (PACHET / "CITESTE.md").read_text(encoding="utf-8")
    assert ".venv/bin/python -m pip install -r requirements.txt" in citeste
    assert ".venv\\Scripts\\python.exe -m pip install -r requirements.txt" in citeste
    agents = (PACHET / "AGENTS.md").read_text(encoding="utf-8")
    assert ".venv/bin/python -m pytest teste -q" in agents
    assert ".venv\\Scripts\\python.exe -m pytest teste -q" in agents
    assert "activa" not in agents.lower()


def test_limita_de_incarcare_este_300_de_secunde():
    js = (LECTIA / "assets" / "js" / "python.js").read_text(encoding="utf-8")
    assert "timpIncarcareMs = 300000" in js
    for fisier in [LECTIA / "PUBLICARE.md", LECTIA / "index.html", LECTIA / "assets" / "js" / "python.js"]:
        assert "120 de secunde" not in fisier.read_text(encoding="utf-8"), fisier


def test_pasul_de_windows_intra_in_folderul_interior():
    html = (LECTIA / "index.html").read_text(encoding="utf-8")
    ecran = html[html.index('data-id="p-pornire"'):html.index('data-id="m-ghiceste"')]
    assert "cd $HOME\\\\Downloads\\\\camara-lectia-2; if (Test-Path camara-lectia-2) { cd camara-lectia-2 }" in ecran
    assert "camara.py" in ecran
