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
    r = camara.rezultat_lunar(DF, "septembrie")
    assert r == 18088.0, f"Am așteptat 18088.0, am primit {r!r}"


def test_rezultat_lunar__noiembrie():
    "Noiembrie dă 6.758,05 lei."
    r = camara.rezultat_lunar(DF, "noiembrie")
    assert r == 6758.05, f"Am așteptat 6758.05, am primit {r!r}"


def test_rezultat_lunar__octombrie():
    "Octombrie dă 10.203,09 lei."
    r = camara.rezultat_lunar(DF, "octombrie")
    assert r == 10203.09, f"Am așteptat 10203.09, am primit {r!r}"


def test_venit_pe_canal__noiembrie_ordonat():
    "Canalele din noiembrie, de la cel mai mare venit la cel mai mic."
    s = camara.venit_pe_canal(DF, "noiembrie")
    canale = ["Căutare", "Reclame", "Email", "Direct"]
    assert list(s.index) == canale, f"Am așteptat canalele {canale}, am primit {list(s.index)!r}"
    assert list(s.values) == VENIT_NOIEMBRIE, f"Am așteptat veniturile {VENIT_NOIEMBRIE}, am primit {list(s.values)!r}"


def test_venit_pe_canal__patru_canale():
    "Rezultatul are exact cele patru canale, fiecare o singură dată."
    s = camara.venit_pe_canal(DF, "septembrie")
    assert len(s) == 4, f"Am așteptat 4 canale, am primit {len(s)}"
    canale = ["Căutare", "Direct", "Email", "Reclame"]
    assert sorted(s.index) == canale, f"Am așteptat canalele {canale}, am primit {sorted(s.index)!r}"


def test_rata_conversie__email_septembrie():
    "Email în septembrie: 5,04 comenzi la 100 de vizite."
    r = camara.rata_conversie(DF, "Email", "septembrie")
    assert r == 5.04, f"Am așteptat 5.04, am primit {r!r}"


def test_rata_conversie__reclame_noiembrie():
    "Reclame în noiembrie: 1,8 comenzi la 100 de vizite."
    r = camara.rata_conversie(DF, "Reclame", "noiembrie")
    assert r == 1.8, f"Am așteptat 1.8, am primit {r!r}"


def test_rata_conversie__toate_lunile():
    "Fără lună: rata pe tot intervalul, nu media ratelor săptămânale."
    indiciu = "Rata se calculează din totalul comenzilor și totalul vizitelor, nu din media ratelor săptămânale."
    r = camara.rata_conversie(DF, "Reclame")
    assert r == 1.82, f"Am așteptat 1.82, am primit {r!r}. {indiciu}"
    r = camara.rata_conversie(DF, "Căutare")
    assert r == 2.51, f"Am așteptat 2.51, am primit {r!r}. {indiciu}"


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
        assert len(bare) == 4, f"Am așteptat 4 bare, am primit {len(bare)}"
        inaltimi = sorted(b.get_height() for b in bare)
        assert inaltimi == sorted(VENIT_NOIEMBRIE), f"Am așteptat înălțimile {sorted(VENIT_NOIEMBRIE)}, am primit {inaltimi!r}"
    finally:
        plt.close(fig)


def test_grafic_canale__axa_de_la_zero():
    "Axa verticală începe de la 0, ca barele să nu mintă."
    fig = camara.grafic_canale(DF, "noiembrie")
    try:
        jos = fig.axes[0].get_ylim()[0]
        assert jos == 0, f"Am așteptat ca axa verticală să înceapă de la 0, începe de la {jos!r}"
    finally:
        plt.close(fig)


def test_grafic_canale__titlu_si_eticheta():
    "Titlul conține luna, iar axa verticală se numește Venit (lei)."
    fig = camara.grafic_canale(DF, "noiembrie")
    try:
        titlu = fig.axes[0].get_title()
        assert "noiembrie" in titlu, f"Am așteptat luna 'noiembrie' în titlu, titlul este {titlu!r}"
        eticheta = fig.axes[0].get_ylabel()
        assert eticheta == "Venit (lei)", f"Am așteptat eticheta 'Venit (lei)', am primit {eticheta!r}"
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
