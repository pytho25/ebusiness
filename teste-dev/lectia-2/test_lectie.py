import json
import textwrap

import pandas as pd
import pytest


def _ultima_linie(folder):
    return json.loads((folder / "jurnal.jsonl").read_text("utf-8").splitlines()[-1])


def test_apelul_ajunge_in_jurnal(folder_lucru):
    from _lectie import unealta

    @unealta
    def dublu(x):
        "Dublează."
        return x * 2

    assert dublu(21) == 42
    linie = _ultima_linie(folder_lucru)
    assert linie["functie"] == "dublu" and linie["argumente"] == ["21"] and linie["rezultat"] == "42"
    assert "ora" in linie
    assert dublu.__doc__ == "Dublează."
    assert dublu.__name__ == "dublu"


def test_eroarea_ajunge_in_jurnal_si_se_propaga(folder_lucru):
    from _lectie import unealta

    @unealta
    def pica():
        raise ValueError("nu")

    with pytest.raises(ValueError):
        pica()
    linie = _ultima_linie(folder_lucru)
    assert linie["eroare"] == "ValueError: nu"
    assert "rezultat" not in linie


def test_dataframe_apare_pe_scurt(folder_lucru):
    from _lectie import unealta

    @unealta
    def numara(df):
        return len(df)

    numara(pd.DataFrame({"a": range(48)}))
    linie = _ultima_linie(folder_lucru)
    assert linie["argumente"] == ["DataFrame(48 rânduri)"]
    assert linie["rezultat"] == "48"


def test_rezultat_lung_este_scurtat(folder_lucru):
    from _lectie import unealta

    @unealta
    def lung():
        return "x" * 500

    lung()
    linie = _ultima_linie(folder_lucru)
    assert 0 < len(linie["rezultat"]) <= 120


def test_jurnal_html_se_reface(folder_lucru):
    from _lectie import unealta

    @unealta
    def salut():
        return "ok"

    salut()
    html = (folder_lucru / "jurnal.html").read_text("utf-8")
    assert "salut" in html
    assert 'http-equiv="refresh"' in html
    assert "http://" not in html and "https://" not in html


def test_ruleaza_teste_intoarce_rezultate_pe_test(folder_lucru):
    from _lectie import ruleaza_teste

    (folder_lucru / "teste").mkdir(exist_ok=True)
    (folder_lucru / "teste" / "__init__.py").write_text("", "utf-8")
    (folder_lucru / "teste" / "test_proba.py").write_text(
        textwrap.dedent(
            '''
            def test_f__trece():
                """Merge."""
                assert 1 == 1


            def test_f__pica():
                """Pica."""
                assert 1 == 2, "nu e egal"


            def test_g__altceva():
                assert False
            '''
        ),
        "utf-8",
    )
    rez = ruleaza_teste("f", "teste.test_proba")
    assert [r["nume"] for r in rez] == ["test_f__trece", "test_f__pica"]
    assert rez[0] == {"nume": "test_f__trece", "descriere": "Merge.", "trecut": True, "mesaj": ""}
    assert rez[1]["descriere"] == "Pica."
    assert rez[1]["trecut"] is False
    assert "nu e egal" in rez[1]["mesaj"]
