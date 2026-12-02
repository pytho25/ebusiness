"""Testele funcțiilor din camara.py (rulează în pytest, local și în pagină)."""

import os
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import camara

DF = camara.incarca()
VENIT_NOIEMBRIE = [37350, 30030, 21285, 20460]


def test_rezultat_lunar__septembrie():
    "Septembrie dă 18.088 lei, ca în Lecția 1."
    assert camara.rezultat_lunar(DF, "septembrie") == 18088.0


def test_rezultat_lunar__noiembrie():
    "Noiembrie dă 6.758,05 lei."
    assert camara.rezultat_lunar(DF, "noiembrie") == 6758.05


def test_rezultat_lunar__octombrie():
    "Octombrie dă 10.203,09 lei."
    assert camara.rezultat_lunar(DF, "octombrie") == 10203.09


def test_venit_pe_canal__noiembrie_ordonat():
    "Canalele din noiembrie, de la cel mai mare venit la cel mai mic."
    s = camara.venit_pe_canal(DF, "noiembrie")
    assert list(s.index) == ["Căutare", "Reclame", "Email", "Direct"]
    assert list(s.values) == VENIT_NOIEMBRIE


def test_venit_pe_canal__patru_canale():
    "Rezultatul are exact cele patru canale, fiecare o singură dată."
    s = camara.venit_pe_canal(DF, "septembrie")
    assert len(s) == 4
    assert sorted(s.index) == ["Căutare", "Direct", "Email", "Reclame"]


def test_rata_conversie__email_septembrie():
    "Email în septembrie: 5,04 comenzi la 100 de vizite."
    assert camara.rata_conversie(DF, "Email", "septembrie") == 5.04


def test_rata_conversie__reclame_noiembrie():
    "Reclame în noiembrie: 1,8 comenzi la 100 de vizite."
    assert camara.rata_conversie(DF, "Reclame", "noiembrie") == 1.8


def test_rata_conversie__toate_lunile():
    "Fără lună: rata pe tot intervalul, nu media ratelor săptămânale."
    assert camara.rata_conversie(DF, "Reclame") == 1.82
    assert camara.rata_conversie(DF, "Căutare") == 2.51


def test_rata_conversie__canal_necunoscut():
    "Un canal scris greșit dă o eroare care arată canalele valide."
    try:
        camara.rata_conversie(DF, "Cautare")
    except ValueError as e:
        mesaj = str(e)
        for canal in ["Căutare", "Direct", "Email", "Reclame"]:
            assert canal in mesaj, f"Mesajul erorii nu conține canalul {canal}"
    else:
        assert False, "Canalul 'Cautare' ar fi trebuit să dea ValueError"


def test_grafic_canale__patru_bare():
    "Graficul are patru bare, cu înălțimea egală cu venitul din noiembrie."
    fig = camara.grafic_canale(DF, "noiembrie")
    try:
        bare = fig.axes[0].patches
        assert len(bare) == 4
        assert sorted(b.get_height() for b in bare) == sorted(VENIT_NOIEMBRIE)
    finally:
        plt.close(fig)


def test_grafic_canale__axa_de_la_zero():
    "Axa verticală începe de la 0, ca barele să nu mintă."
    fig = camara.grafic_canale(DF, "noiembrie")
    try:
        assert fig.axes[0].get_ylim()[0] == 0
    finally:
        plt.close(fig)


def test_grafic_canale__titlu_si_eticheta():
    "Titlul conține luna, iar axa verticală se numește Venit (lei)."
    fig = camara.grafic_canale(DF, "noiembrie")
    try:
        assert "noiembrie" in fig.axes[0].get_title()
        assert fig.axes[0].get_ylabel() == "Venit (lei)"
    finally:
        plt.close(fig)


def test_grafic_canale__salveaza_fisier():
    "Dacă primește o cale, funcția salvează graficul în acel fișier."
    with tempfile.TemporaryDirectory() as folder:
        cale = os.path.join(folder, "grafic.png")
        fig = camara.grafic_canale(DF, "noiembrie", cale=cale)
        plt.close(fig)
        assert os.path.exists(cale), "Fișierul nu a fost creat"
        assert os.path.getsize(cale) > 0, "Fișierul este gol"
