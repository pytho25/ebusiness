import filecmp
import json
import textwrap
from pathlib import Path

from _lectie import ruleaza_teste
from solutii import SOLUTII, compune

RADACINA = Path(__file__).resolve().parents[2]
FUNCTII = ["rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"]


def _scrie_camara(folder, text):
    (folder / "camara.py").write_text(text, encoding="utf-8")


def test_sablonul_se_importa_si_toate_testele_pica(folder_lucru):
    _scrie_camara(folder_lucru, (folder_lucru / "camara_sablon.py").read_text(encoding="utf-8"))
    for f in FUNCTII:
        rezultate = ruleaza_teste(f)
        assert rezultate, f"niciun test pentru {f}"
        for r in rezultate:
            assert r["trecut"] is False, r["nume"]
            assert "nu este terminată" in r["mesaj"], r


def test_solutiile_trec_toate_testele(folder_lucru):
    _scrie_camara(folder_lucru, compune(SOLUTII))
    toate = [r for f in FUNCTII for r in ruleaza_teste(f)]
    assert len(toate) == 13
    for r in toate:
        assert r["trecut"] is True, r
        assert r["descriere"], r["nume"]


def test_media_ratelor_este_prinsa(folder_lucru):
    gresit = dict(SOLUTII)
    gresit["rata_conversie"] = {
        "doc": SOLUTII["rata_conversie"]["doc"],
        "corp": (
            '    selectie = df[df["canal"] == canal]\n'
            '    if luna is not None:\n'
            '        selectie = selectie[selectie["luna"] == luna]\n'
            '    return round((selectie["comenzi"] / selectie["vizite"]).mean() * 100, 2)'
        ),
    }
    _scrie_camara(folder_lucru, compune(gresit))
    rezultate = {r["nume"]: r for r in ruleaza_teste("rata_conversie")}
    r = rezultate["test_rata_conversie__toate_lunile"]
    assert r["trecut"] is False
    assert r["mesaj"]


def test_fisierele_de_date_sunt_identice():
    sursa = RADACINA / "suport-curs" / "date" / "camara_saptamanal.csv"
    for copie in [
        RADACINA / "lectia-2" / "pachet" / "date" / "camara_saptamanal.csv",
        RADACINA / "lectia-2" / "date" / "camara_saptamanal.csv",
    ]:
        assert filecmp.cmp(sursa, copie, shallow=False), copie


# ---------- fisierele de referinta pentru camara.js ----------
# Regenerare: PYTHONPATH=lectia-2/pachet:teste-dev/lectia-2 .venv-dev/bin/python teste-dev/lectia-2/test_camara_referinta.py

JS = Path(__file__).resolve().parent / "js"


def _referinte():
    """(camara.py compus de Python, solutiile in forma pe care o primeste camara.js)."""
    solutii = {
        nume: {"corp": textwrap.dedent(s["corp"]), "doc": s["doc"].strip(), "trecut": True}
        for nume, s in SOLUTII.items()
    }
    return compune(SOLUTII), json.dumps(solutii, ensure_ascii=False, indent=2) + "\n"


def test_referintele_pentru_camara_js_sunt_la_zi():
    camara, solutii = _referinte()
    assert (JS / "camara_referinta.py.txt").read_text(encoding="utf-8") == camara
    assert (JS / "camara_solutii.json").read_text(encoding="utf-8") == solutii


if __name__ == "__main__":
    _camara, _solutii = _referinte()
    (JS / "camara_referinta.py.txt").write_text(_camara, encoding="utf-8")
    (JS / "camara_solutii.json").write_text(_solutii, encoding="utf-8")
