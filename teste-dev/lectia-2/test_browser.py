import base64
import json
import re
from pathlib import Path

from playwright.sync_api import expect

from solutii import SABLON, SOLUTII, compune

EM = chr(0x2014)
EN = chr(0x2013)
PAGINA = Path(__file__).resolve().parents[2] / "lectia-2"


ECRANE_1 = [
    "d-rol", "d-predictie",
    "a1-glisor", "a1-cosuri", "a1-lista", "a1-dictionar",
    "a2-predictie", "a2-pas", "a2-gol",
    "a3-coloana", "a3-celula", "a3-selectie", "a3-gol-filtru", "a3-gol-coloana", "a3-constructor",
]

ECRANE_2 = [
    "a4-anatomie", "a4-ordine", "a4-greseala", "a4-f1", "a4-f2", "a4-f3", "a4-docstring",
    "a5-potrivire", "a5-gol-bare", "a5-axa", "a5-f4",
]
ECRANE = ECRANE_1 + ECRANE_2


def ecran_vizibil(page):
    return page.evaluate(
        "[...document.querySelectorAll('main .screen')].filter(s => !s.hidden).map(s => s.dataset.id)"
    )


def test_nicio_cerere_in_afara_site_ului(page, site):
    cereri = []
    page.on("request", lambda r: cereri.append(r.url))
    page.goto(site)
    page.wait_for_load_state("networkidle")
    assert cereri, "pagina nu a facut nicio cerere"
    straine = [
        u for u in cereri if not (u.startswith(site) or u.startswith("data:") or u.startswith("blob:"))
    ]
    assert straine == []


def test_fonturile_locale_se_incarca(page, site):
    page.goto(site)
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    familii = page.evaluate(
        "[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/\"/g, ''))"
    )
    assert "Bricolage Grotesque" in familii
    assert "Instrument Sans" in familii


def test_porneste_pe_primul_ecran_cu_un_singur_ecran_vizibil(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    assert ecran_vizibil(page) == [ECRANE_1[0]]
    assert page.locator("#bInapoi").is_disabled()


def test_revine_la_acelasi_ecran_dupa_reincarcare(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.click("#bInainte")
    assert ecran_vizibil(page) == [ECRANE_1[1]]
    page.reload()
    assert ecran_vizibil(page) == [ECRANE_1[1]]
    page.keyboard.press("End")
    ultimul = ecran_vizibil(page)
    assert ultimul not in ([ECRANE_1[0]], [ECRANE_1[1]])
    page.reload()
    assert ecran_vizibil(page) == ultimul
    assert page.locator("#bInainte").is_disabled()


def test_sagetile_si_cuprinsul_schimba_ecranul(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.keyboard.press("ArrowRight")
    assert ecran_vizibil(page) == [ECRANE_1[1]]
    page.keyboard.press("ArrowLeft")
    assert ecran_vizibil(page) == [ECRANE_1[0]]
    page.keyboard.press("End")
    assert ecran_vizibil(page) not in ([ECRANE_1[0]], [ECRANE_1[1]])
    page.keyboard.press("o")
    assert page.locator("#peste").is_visible()
    page.click(f"#cuprins button[data-id='{ECRANE_1[1]}']")
    assert not page.locator("#peste").is_visible()
    assert ecran_vizibil(page) == [ECRANE_1[1]]


def test_id_salvat_necunoscut_cade_pe_primul_ecran(page, site):
    page.goto(site)
    page.evaluate("localStorage.setItem('lectia2.v1', JSON.stringify({ecran: 'nu-exista'}))")
    page.reload()
    assert ecran_vizibil(page) == [ECRANE_1[0]]


def test_stergerea_progresului_goleste_starea(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.click("#bInainte")
    page.evaluate("window.lectia2.stare.pune('rezolvate', {a: true})")
    assert page.evaluate("JSON.parse(localStorage.getItem('lectia2.v1')).rezolvate.a") is True
    page.evaluate("window.__marcaj = 1")
    page.click("#tMeniu")
    with page.expect_navigation():
        page.click("#bReset")
    assert page.evaluate("window.__marcaj") is None  # pagina s-a reincarcat
    assert ecran_vizibil(page) == [ECRANE_1[0]]
    salvat = page.evaluate("JSON.parse(localStorage.getItem('lectia2.v1'))")
    assert salvat == {"ecran": ECRANE_1[0]}
    assert page.evaluate("window.lectia2.stare.ia('rezolvate')") is None


def test_porneste_si_navigheaza_cand_localstorage_arunca(page, site):
    erori = []
    page.on("pageerror", lambda e: erori.append(str(e)))
    page.add_init_script(
        "Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('blocat', 'SecurityError'); }});"
    )
    page.goto(site)
    assert ecran_vizibil(page) == [ECRANE_1[0]]
    page.click("#bInainte")
    assert ecran_vizibil(page) == [ECRANE_1[1]]
    page.keyboard.press("ArrowLeft")
    assert ecran_vizibil(page) == [ECRANE_1[0]]
    assert erori == []


def test_fara_erori_in_consola(page, site):
    erori = []
    page.on("console", lambda m: erori.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: erori.append(str(e)))
    page.goto(site)
    page.wait_for_load_state("networkidle")
    assert erori == []


def test_fara_liniuta_de_dialog_in_pagina():
    radacini = [PAGINA, Path(__file__).resolve().parent]
    fisiere = [
        f
        for r in radacini
        for f in r.rglob("*")
        if f.is_file() and "__pycache__" not in f.parts and ".pytest_cache" not in f.parts
    ]
    assert len(fisiere) >= 10
    citite = 0
    for f in fisiere:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # fisier binar (woff2, zip, png)
        citite += 1
        assert EM not in text, f"em dash in {f}"
        assert EN not in text, f"en dash in {f}"
    assert citite >= 10


# ---------- exercitii fara cod (pagina de proba) ----------


def deschide_exercitii(page, adresa, curat=True):
    page.goto(adresa)
    if curat:
        page.evaluate("localStorage.clear()")
        page.reload()
    page.wait_for_function("window.gata === true")


def rezolvat(page, id_):
    return page.evaluate(f"window.lectia2.stare.ia('rezolvate', {{}})['{id_}']")


def test_cosuri_prin_click_se_rezolva_si_ramane_bifat_dupa_reincarcare(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-cosuri']")
    # o asezare gresita mai intai: "Email" in cosul Numar
    ex.locator(".carton", has_text="Email").click()
    ex.locator(".cos[data-cos='numar']").click()
    ex.locator(".ex-verifica").click()
    assert "ex-gresit" in (ex.locator(".carton", has_text="Email").get_attribute("class") or "")
    assert rezolvat(page, "t-cosuri") is None
    # acum asezarea corecta
    for text, c in [("150", "numar"), ("Email", "text"), ("3.5", "numar")]:
        ex.locator(".carton", has_text=text).click()
        ex.locator(f".cos[data-cos='{c}']").click()
    ex.locator(".ex-verifica").click()
    assert "rezolvat" in ex.get_attribute("class")
    assert rezolvat(page, "t-cosuri") is True
    assert page.evaluate("window.rezolvateEv.includes('t-cosuri')") is True
    deschide_exercitii(page, pagina_exercitii, curat=False)
    ex = page.locator("[data-id='t-cosuri']")
    assert "rezolvat" in ex.get_attribute("class")
    assert ex.locator(".cos[data-cos='text'] .carton").count() == 1
    assert ex.locator(".cos[data-cos='numar'] .carton").count() == 2


def test_alegere_predictie_ascunde_rezultatul_pana_la_alegere(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-alegere']")
    assert ex.locator(".ex-rez").is_hidden()
    ex.locator(".opt[data-i='0']").click()
    assert ex.locator(".ex-rez").is_visible()
    assert "300" in ex.locator(".ex-rez").inner_text()
    assert rezolvat(page, "t-alegere") is None
    ex.locator(".opt[data-i='1']").click()
    assert rezolvat(page, "t-alegere") is True


def test_glisor_schimba_codul_si_rezultatul(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-glisor']")
    assert "venit = 4000" in ex.locator(".ex-rez-val").inner_text()
    for nume, val in [("pret", 150), ("comenzi", 60)]:
        page.evaluate(
            "([n, v]) => { const i = document.querySelector(\"[data-id='t-glisor'] input[data-nume='\" + n + \"']\"); "
            "i.value = v; i.dispatchEvent(new Event('input', {bubbles: true})); }",
            [nume, val],
        )
    assert "pret = 150" in ex.locator(".ex-cod").inner_text()
    assert "comenzi = 60" in ex.locator(".ex-cod").inner_text()
    assert "venit = 9000" in ex.locator(".ex-rez-val").inner_text()


def test_ordine_accepta_orice_ordine_valida_prin_click(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-ordine']")

    def texte():
        return [t.strip() for t in ex.locator(".linie").all_inner_texts()]

    assert texte() == ["c = a + b", "a = 1", "b = 2"]
    ex.locator(".linie", has_text="c = a + b").click()
    ex.locator(".linie", has_text="b = 2").click()
    assert texte() == ["b = 2", "a = 1", "c = a + b"]
    # a doua ordine acceptata: b, a, c
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-ordine") is True


def test_ordine_gresita_nu_se_rezolva(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-ordine']")
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-ordine") is None


def test_potrivire_click_stanga_apoi_dreapta(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-potrivire']")
    ex.locator(".p-stanga[data-i='0']").click()
    ex.locator(".p-dreapta[data-i='0']").click()
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-potrivire") is None
    for st, dr in [(0, 1), (1, 2), (2, 0)]:
        ex.locator(f".p-stanga[data-i='{st}']").click()
        ex.locator(f".p-dreapta[data-i='{dr}']").click()
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-potrivire") is True


def test_click_pe_elementul_cerut(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-click']")
    ex.locator("[data-tinta='l1']").click()
    assert rezolvat(page, "t-click") is None
    ex.locator("[data-tinta='l2']").click()
    assert rezolvat(page, "t-click") is True


def test_gol_piesa_in_gol_se_rezolva(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-gol']")
    ex.locator(".piesa", has_text="Email").click()
    ex.locator(".gol[data-i='0']").click()
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-gol") is None
    ex.locator(".piesa", has_text="Reclame").click()
    ex.locator(".gol[data-i='0']").click()
    ex.locator(".ex-verifica").click()
    assert rezolvat(page, "t-gol") is True


def test_pas_cu_pas_arata_variabilele_si_se_rezolva_la_final(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-pas']")
    assert "pret" in ex.locator(".ex-vars").inner_text()
    assert "venit" not in ex.locator(".ex-vars").inner_text()
    ex.locator(".ex-urmator").click()
    assert rezolvat(page, "t-pas") is None
    ex.locator(".ex-urmator").click()
    assert "9000" in ex.locator(".ex-vars").inner_text()
    assert rezolvat(page, "t-pas") is True


def test_copiere_se_bifeaza_singur(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-copiere']")
    assert "python -m pip --version" in ex.locator("pre").inner_text()
    ex.locator("input[type='checkbox']").check()
    assert rezolvat(page, "t-copiere") is True


def test_exercitiile_se_monteaza_fara_erori(page, pagina_exercitii):
    erori = []
    page.on("console", lambda m: erori.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: erori.append(str(e)))
    deschide_exercitii(page, pagina_exercitii)
    assert page.locator(".ex").count() == 9
    assert page.locator(".ex.montat").count() == 9
    assert erori == []


# ---------- Python in pagina (Pyodide in worker) ----------

# Pyodide, pandas si matplotlib se incarca in cateva secunde; pe o masina lenta, mai mult.
TIMP_PYTHON = 180_000
MESAJ_TIMP = "Codul a rulat prea mult și a fost oprit. Verifică buclele."
COD_SEPTEMBRIE = (
    "import pandas as pd\n"
    'df = pd.read_csv("date/camara_saptamanal.csv")\n'
    'round(df[df.luna == "septembrie"].contributie.sum() - 10000, 2)'
)


def deschide_python(page, adresa):
    page.goto(adresa)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_function("window.gata === true", timeout=10_000)
    page.set_default_timeout(TIMP_PYTHON)


def in_pagina(page, corp, arg=None):
    """Ruleaza in pagina corpul unei functii async cu argumentul `a`, cel mult TIMP_PYTHON.

    page.evaluate nu are limita de timp: fara ea, o promisiune care nu se rezolva ar bloca suita.
    """
    return page.evaluate(
        "async (a) => Promise.race([(async () => {" + corp + "})(), new Promise((_, r) => "
        f"setTimeout(() => r(new Error('proba a depasit timpul')), {TIMP_PYTHON}))])",
        arg,
    )


def asteapta_python(page, python="window.py"):
    """Asteapta incarcarea pornita (sau o porneste); daca pica, testul arata de ce."""
    eroare = in_pagina(
        page,
        f"try {{ await {python}.porneste(); return null; }} "
        "catch (e) { return String(e) + (e.cause ? ' (cauza: ' + String(e.cause) + ')' : ''); }",
    )
    assert eroare is None, eroare


def ruleaza(page, cod):
    asteapta_python(page)
    return in_pagina(page, "return window.py.ruleaza(a);", cod)


def ruleaza_testele(page, camara, functie):
    asteapta_python(page)
    return in_pagina(page, "return window.py.testeaza(a[0], a[1]);", [camara, functie])


def test_python_calculeaza_rezultatul_din_lectia_1(page, pagina_python):
    deschide_python(page, pagina_python)
    assert page.evaluate("window.py.stare()") == "neincarcat"
    stari = in_pagina(
        page,
        "const s = []; window.py.laSchimbare((x) => s.push(x)); "
        "await Promise.all([window.py.porneste(), window.py.porneste()]); await window.py.porneste(); return s;",
    )
    assert stari == ["incarca", "gata"]
    r = ruleaza(page, COD_SEPTEMBRIE)
    assert r == {"ok": True, "stdout": "", "valoare": "18088.0", "eroare": None, "imagini": []}
    r = ruleaza(page, 'print("salut")\nprint(2 + 3)')
    assert r["ok"] is True
    assert r["stdout"] == "salut\n5\n"
    assert r["valoare"] is None
    # fiecare rulare porneste cu variabile curate
    r = ruleaza(page, "df")
    assert r["ok"] is False
    assert "NameError" in r["eroare"]


def test_bucla_infinita_este_oprita_si_urmatoarea_rulare_merge(page, pagina_python):
    deschide_python(page, pagina_python)
    r = in_pagina(
        page,
        """
        const p = window.creeazaPython({ timpMs: 3000 });
        await p.porneste();
        const t0 = performance.now();
        const bucla = await p.ruleaza("while True: pass");
        const durata = performance.now() - t0;
        const dupa = await p.ruleaza("1 + 1");
        return { bucla, durata, dupa, stare: p.stare() };
        """,
    )
    assert r["bucla"]["ok"] is False
    assert "prea mult" in r["bucla"]["eroare"]
    assert r["bucla"]["eroare"] == MESAJ_TIMP
    assert 2900 <= r["durata"] < 15000
    assert r["dupa"]["ok"] is True
    assert r["dupa"]["valoare"] == "2"
    assert r["stare"] == "gata"


def test_eroarea_arata_linia_studentului(page, pagina_python):
    deschide_python(page, pagina_python)
    r = ruleaza(page, "x = 1\ny = x + nedefinit")
    assert r["ok"] is False
    assert "NameError" in r["eroare"]
    assert "linia 2" in r["eroare"]
    assert r["valoare"] is None
    # eroarea ridicata adanc in pandas arata tot linia din codul studentului
    r = ruleaza(page, 'import pandas as pd\n\npd.read_csv("nu_exista.csv")')
    assert r["ok"] is False
    assert "FileNotFoundError" in r["eroare"]
    assert "linia 3" in r["eroare"]
    r = ruleaza(page, "a = 1\nb = (\n")
    assert r["ok"] is False
    assert "SyntaxError" in r["eroare"]
    assert "linia 2" in r["eroare"]


def test_grafic_matplotlib_iese_ca_imagine(page, pagina_python):
    deschide_python(page, pagina_python)
    r = ruleaza(page, 'import matplotlib.pyplot as plt\nplt.bar(["Email", "Direct"], [3, 5])\nprint("gata")')
    assert r["ok"] is True
    assert r["stdout"] == "gata\n"
    assert len(r["imagini"]) == 1
    assert r["imagini"][0].startswith("data:image/png;base64,")
    png = base64.b64decode(r["imagini"][0].split(",", 1)[1])
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    # figurile sunt inchise dupa citire
    r = ruleaza(page, "import matplotlib.pyplot as plt\nlen(plt.get_fignums())")
    assert r["valoare"] == "0"
    assert r["imagini"] == []


def test_testeaza_cu_solutiile_trece_si_cu_sablonul_pica(page, pagina_python):
    deschide_python(page, pagina_python)
    solutie = compune(SOLUTII)
    sablon = SABLON.read_text(encoding="utf-8")
    r = ruleaza_testele(page, solutie, "rezultat_lunar")
    assert r["ok"] is True
    assert [t["nume"] for t in r["teste"]] == [
        "test_rezultat_lunar__septembrie",
        "test_rezultat_lunar__noiembrie",
        "test_rezultat_lunar__octombrie",
    ]
    assert all(t["trecut"] for t in r["teste"])
    assert r["teste"][0]["descriere"] == "Septembrie dă 18.088 lei, ca în Lecția 1."
    # codul nou se vede la fiecare apel: sablonul pica dupa solutie
    r = ruleaza_testele(page, sablon, "rezultat_lunar")
    assert r["ok"] is False
    assert len(r["teste"]) == 3
    assert not any(t["trecut"] for t in r["teste"])
    assert all("nu este terminată" in t["mesaj"] for t in r["teste"])
    # si solutia trece din nou dupa sablon, pentru toate functiile
    for functie in ("rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"):
        r = ruleaza_testele(page, solutie, functie)
        assert r["ok"] is True, (functie, r)
        assert r["teste"], functie
    assert ruleaza_testele(page, solutie, "nu_exista") == {"ok": False, "teste": []}


def test_sintaxa_stricata_nu_arunca(page, pagina_python):
    deschide_python(page, pagina_python)
    r = ruleaza_testele(page, "def f(:\n", "rezultat_lunar")
    assert r["ok"] is False
    assert len(r["teste"]) == 1
    assert r["teste"][0]["trecut"] is False
    assert "SyntaxError" in r["teste"][0]["mesaj"]
    # workerul ramane bun de folosit
    assert ruleaza_testele(page, compune(SOLUTII), "rezultat_lunar")["ok"] is True


def test_incarcarea_esuata_arata_mesaj_si_reincercare(page, pagina_python):
    page.route("**/pyodide.asm.wasm", lambda route: route.abort())
    deschide_python(page, pagina_python)
    cod = page.locator("[data-id='t-cod']")
    page.evaluate("() => { window.py.porneste().catch(() => {}); }")
    page.wait_for_function("window.py.stare() === 'eroare'")
    expect(cod.locator(".ex-py-stare")).to_contain_text("nu s-a putut încărca")
    expect(cod.get_by_role("button", name="Încearcă din nou")).to_be_visible()
    expect(cod.get_by_role("button", name="Rulează")).to_have_count(0)
    # un exercitiu fara Python merge normal
    page.locator("[data-id='t-alegere'] .opt[data-i='1']").click()
    assert rezolvat(page, "t-alegere") is True
    # cu reteaua refacuta, reincercarea porneste Python si exercitiul se poate rula
    page.unroute("**/pyodide.asm.wasm")
    cod.get_by_role("button", name="Încearcă din nou").click()
    asteapta_python(page)
    cod.get_by_role("button", name="Rulează").click()
    expect(cod.locator(".ex-fb")).to_contain_text("Corect", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-cod") is True


def test_wasm_stricat_da_eroare_in_loc_de_asteptare(page, pagina_python):
    page.route(
        "**/pyodide.asm.wasm",
        lambda route: route.fulfill(status=200, content_type="application/wasm", body=b"nu este wasm"),
    )
    deschide_python(page, pagina_python)
    page.evaluate("() => { window.py.porneste().catch(() => {}); }")
    page.wait_for_function("window.py.stare() === 'eroare'", timeout=30_000)
    # o rulare cere din nou pornirea, care pica la fel: raspunsul vine, cu mesaj
    r = in_pagina(page, "return window.py.ruleaza('1 + 1');")
    assert r["ok"] is False
    assert "nu s-a putut încărca" in r["eroare"]
    assert page.evaluate("window.py.stare()") == "eroare"


def test_incarcarea_blocata_se_opreste_la_limita_si_se_poate_reincerca(page, pagina_python):
    blocate = []
    # cererea pentru .wasm nu primeste niciun raspuns: incarcarea sta, fara sa pice
    page.route("**/pyodide.asm.wasm", lambda route: blocate.append(route))
    # limita trebuie sa lase loc incarcarii reale de la reincercare (aici, cam 5 s)
    deschide_python(page, pagina_python + "?timpIncarcareMs=15000")
    cod = page.locator("[data-id='t-cod']")
    t0 = page.evaluate("performance.now()")
    page.evaluate("() => { window.py.porneste().catch((e) => { window.eroarePornire = e.message; }); }")
    page.wait_for_function("window.py.stare() === 'eroare'", timeout=60_000)
    durata = page.evaluate("performance.now()") - t0
    assert blocate, "cererea pentru .wasm nu a fost oprita de proba"
    assert 14_900 <= durata < 40_000
    mesaj = "Încărcarea Python a durat prea mult și a fost oprită. Încearcă din nou."
    assert page.evaluate("window.eroarePornire") == mesaj
    assert page.evaluate("window.py.mesajEroare()") == mesaj
    expect(cod.locator(".ex-py-stare")).to_have_text(mesaj)
    expect(cod.get_by_role("button", name="Rulează")).to_have_count(0)
    # fara blocaj, reincercarea porneste o incarcare noua, care reuseste
    page.unroute("**/pyodide.asm.wasm")
    cod.get_by_role("button", name="Încearcă din nou").click()
    asteapta_python(page)
    assert page.evaluate("window.py.mesajEroare()") is None
    cod.get_by_role("button", name="Rulează").click()
    expect(cod.locator(".ex-fb")).to_contain_text("Corect", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-cod") is True


def test_exercitiul_cod_ruleaza_arata_eroarea_si_verifica(page, pagina_python):
    deschide_python(page, pagina_python)
    cod = page.locator("[data-id='t-cod']")
    expect(cod.get_by_role("button", name="Pornește Python")).to_be_visible()
    cod.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    editor = cod.locator("textarea")
    editor.fill("1 + 1")
    cod.get_by_role("button", name="Rulează").click()
    expect(cod.locator(".ex-valoare")).to_have_text("2", timeout=TIMP_PYTHON)
    expect(cod.locator(".ex-fb")).to_contain_text("nu este cel așteptat", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-cod") is None
    editor.fill("x = (")
    cod.get_by_role("button", name="Rulează").click()
    expect(cod.locator(".ex-py-eroare")).to_contain_text("SyntaxError", timeout=TIMP_PYTHON)
    expect(cod.locator(".ex-py-eroare")).to_contain_text("linia 1", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-cod") is None
    editor.fill('print("18088.0")')
    cod.get_by_role("button", name="Rulează").click()
    expect(cod.locator(".ex-stdout")).to_have_text("18088.0", timeout=TIMP_PYTHON)
    expect(cod.locator(".ex-fb")).to_contain_text("Corect", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-cod") is True


def test_constructor_genereaza_linia_si_arata_tabelul(page, pagina_python):
    deschide_python(page, pagina_python)
    asteapta_python(page)
    ex = page.locator("[data-id='t-constructor']")
    expect(ex.locator(".ex-linie")).to_have_text('df.groupby("___")["___"].___()')
    ex.locator("select[data-nume='grupeaza']").select_option("luna")
    ex.locator("select[data-nume='coloana']").select_option("contributie")
    ex.locator("select[data-nume='operatie']").select_option("mean")
    expect(ex.locator(".ex-linie")).to_have_text('df.groupby("luna")["contributie"].mean()')
    ex.get_by_role("button", name="Rulează").click()
    expect(ex.locator(".ex-valoare")).to_contain_text("septembrie", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-constructor") is None
    ex.locator("select[data-nume='operatie']").select_option("sum")
    expect(ex.locator(".ex-linie")).to_have_text('df.groupby("luna")["contributie"].sum()')
    ex.get_by_role("button", name="Rulează").click()
    for cifra in ("28088", "20203.09", "16758.05"):
        expect(ex.locator(".ex-valoare")).to_contain_text(cifra, timeout=TIMP_PYTHON)
    expect(ex.locator(".ex-fb")).to_contain_text("Corect", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-constructor") is True


def test_python_nu_cere_nimic_din_afara_site_ului(page, pagina_python):
    cereri = []
    erori = []
    page.on("request", lambda r: cereri.append(r.url))
    page.on("console", lambda m: erori.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: erori.append(str(e)))
    deschide_python(page, pagina_python)
    r = ruleaza(page, "import pandas, matplotlib\nimport matplotlib.pyplot as plt\nplt.plot([1, 2])\n1")
    assert r["ok"] is True
    origine = pagina_python.split("teste-dev/")[0]
    for sfarsit in ("pyodide.asm.wasm", "python_stdlib.zip", ".whl", "camara_saptamanal.csv", "test_camara.py"):
        assert any(u.endswith(sfarsit) for u in cereri), sfarsit
    straine = [
        u for u in cereri if not (u.startswith(origine) or u.startswith("data:") or u.startswith("blob:"))
    ]
    assert straine == []
    assert erori == []


def test_python_porneste_la_intrarea_in_actul_1(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.set_default_timeout(TIMP_PYTHON)
    acte = page.evaluate("[...document.querySelectorAll('main .screen')].map(s => s.dataset.act)")
    ids = page.evaluate("[...document.querySelectorAll('main .screen')].map(s => s.dataset.id)")
    primul = acte.index("1")
    assert primul > 0
    indicator = page.locator("#stare-python")
    for _ in range(primul - 1):
        page.click("#bInainte")
    assert ecran_vizibil(page) == [ids[primul - 1]]
    assert page.evaluate("window.lectia2.python.stare()") == "neincarcat"
    page.click("#bInainte")
    # navigarea nu asteapta Python
    assert ecran_vizibil(page) == [ids[primul]]
    assert page.evaluate("window.lectia2.python.stare()") == "incarca"
    expect(indicator).to_have_attribute("data-stare", "incarca")
    asteapta_python(page, "window.lectia2.python")
    expect(indicator).to_have_attribute("data-stare", "gata")
    expect(indicator).to_contain_text("Python")
    # inapoi si inainte nu mai incarca o data
    page.click("#bInapoi")
    page.click("#bInainte")
    assert page.evaluate("window.lectia2.python.stare()") == "gata"


# ---------- fix round 1 ----------


def test_config_stricat_nu_opreste_celelalte_exercitii(page, pagina_exercitii):
    erori_consola = []
    page.on("console", lambda m: erori_consola.append(m.text) if m.type == "error" else None)
    page.goto(pagina_exercitii.replace("exercitii.html", "exercitii-stricate.html"))
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_function("window.gata === true")
    rupt = page.locator("[data-id='s-rupt']")
    assert "nu s-a putut încărca" in rupt.inner_text()
    assert "nu s-a putut încărca" in page.locator("[data-id='s-pas-gol']").inner_text()
    assert any("s-rupt" in t for t in erori_consola)
    bun = page.locator("[data-id='s-bun']")
    assert "montat" in bun.get_attribute("class")
    bun.locator(".opt[data-i='0']").click()
    assert rezolvat(page, "s-bun") is True


def test_pas_cu_un_singur_pas_nu_e_rezolvat_la_montare(page, pagina_exercitii):
    page.goto(pagina_exercitii.replace("exercitii.html", "exercitii-stricate.html"))
    page.evaluate("localStorage.clear()")
    page.reload()
    page.wait_for_function("window.gata === true")
    assert rezolvat(page, "s-pas-unul") is None
    page.locator("[data-id='s-pas-unul'] .ex-urmator").click()
    assert rezolvat(page, "s-pas-unul") is True


def test_potrivire_pastreaza_focusul_la_tastatura(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-potrivire']")
    ex.locator(".p-stanga[data-i='1']").focus()
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.className.includes('p-stanga') && document.activeElement.dataset.i") == "1"
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.dataset.i") == "2"
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    # focus pe prima piesa din dreapta, Enter o leaga de elementul ales
    ex.locator(".p-dreapta[data-i='0']").focus()
    page.keyboard.press("Space")
    assert page.evaluate("document.activeElement.className.includes('p-dreapta') && document.activeElement.dataset.i") == "0"


def test_gol_piesa_nu_ramane_apasata_dupa_asezare(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    ex = page.locator("[data-id='t-gol']")
    piesa = ex.locator(".piesa", has_text="Reclame")
    piesa.click()
    assert piesa.get_attribute("aria-pressed") == "true"
    ex.locator(".gol[data-i='0']").click()
    assert piesa.get_attribute("aria-pressed") == "false"
    assert ex.locator(".piesa[aria-pressed='true']").count() == 0


def test_alegere_restaurata_are_varianta_corecta_apasata(page, pagina_exercitii):
    deschide_exercitii(page, pagina_exercitii)
    page.locator("[data-id='t-alegere'] .opt[data-i='1']").click()
    deschide_exercitii(page, pagina_exercitii, curat=False)
    assert page.locator("[data-id='t-alegere'] .opt[data-i='1']").get_attribute("aria-pressed") == "true"


# ---------- Task 7: editorul de functii si camara.py ----------


def corp_solutie(nume):
    """Corpul de referinta al functiei, fara indentarea de 4 spatii din camara.py."""
    return "\n".join(l[4:] for l in SOLUTII[nume]["corp"].split("\n"))


def test_functia_cu_sintaxa_stricata_compusa_cu_doarTrecute_se_importa(page, pagina_python):
    deschide_python(page, pagina_python)
    asteapta_python(page)
    sablon = SABLON.read_text(encoding="utf-8")
    functii = {
        "rezultat_lunar": {"corp": corp_solutie("rezultat_lunar"), "trecut": True},
        "rata_conversie": {"corp": "return 1 +", "trecut": False},
    }
    arg = {"sablon": sablon, "functii": functii}
    camara_js = (
        "const m = await import('/lectia-2/assets/js/camara.js');"
        "return [m.compuneCamara(a.sablon, a.functii, {doarTrecute: true}), m.compuneCamara(a.sablon, a.functii)];"
    )
    cu_doar_trecute, fara = in_pagina(page, camara_js, arg)
    # fara doarTrecute fisierul nu se poate importa: proba chiar prinde ceva
    r = ruleaza_testele(page, fara, "rezultat_lunar")
    assert r["ok"] is False
    assert "SyntaxError" in r["teste"][0]["mesaj"]
    # cu doarTrecute, functia terminata isi trece testele, iar cea stricata e doar neterminata
    r = ruleaza_testele(page, cu_doar_trecute, "rezultat_lunar")
    assert r["ok"] is True, r
    assert len(r["teste"]) == 3
    r = ruleaza_testele(page, cu_doar_trecute, "rata_conversie")
    assert r["ok"] is False
    assert all("SyntaxError" not in t["mesaj"] for t in r["teste"])
    assert all("nu este terminată" in t["mesaj"] for t in r["teste"])


def test_editorul_bifeaza_testele_si_pastreaza_codul(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-functie']")
    # cat timp Python nu e pornit, nu se poate rula
    expect(ex.get_by_role("button", name="Pornește Python")).to_be_visible()
    ex.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    expect(ex.locator(".ex-semnatura")).to_contain_text("def rezultat_lunar(df, luna):")
    expect(ex.locator(".ex-semnatura")).to_contain_text("Contribuția lunii minus costurile fixe")
    editor = ex.locator("textarea")
    # corpul gresit: testele pica si se vede mesajul primului test picat
    editor.fill("return 0")
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-test.bad").first).to_be_visible(timeout=TIMP_PYTHON)
    expect(ex.locator(".ex-test")).to_have_count(3)
    assert ex.locator(".ex-mesaj-test").inner_text().strip() != ""
    assert rezolvat(page, "t-functie") is None
    # corpul de referinta: trei teste verzi
    editor.fill(corp_solutie("rezultat_lunar"))
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-test.ok")).to_have_count(3, timeout=TIMP_PYTHON)
    expect(ex.locator(".ex-test.bad")).to_have_count(0)
    expect(ex.locator(".ex-test").first).to_contain_text("Septembrie dă 18.088 lei")
    expect(ex.locator(".ex-fb")).to_contain_text("Corect")
    assert rezolvat(page, "t-functie") is True
    stare = page.evaluate("window.lectia2.stare.ia('functii')")
    assert stare["rezultat_lunar"]["trecut"] is True
    assert stare["rezultat_lunar"]["corp"] == corp_solutie("rezultat_lunar")
    # dupa reincarcare: corpul este in zona de scris, exercitiul ramane rezolvat
    page.reload()
    page.wait_for_function("window.gata === true", timeout=10_000)
    ex = page.locator("[data-id='t-functie']")
    expect(ex.locator("textarea")).to_have_value(corp_solutie("rezultat_lunar"))
    expect(ex.locator(".ex-fb")).to_contain_text("Corect")
    # "Readu scheletul" pune la loc scheletul
    ex.get_by_role("button", name="Readu scheletul").click()
    expect(ex.locator("textarea")).to_have_value('raise NotImplementedError("rezultat_lunar nu este terminată")')


def test_editorul_cu_sintaxa_stricata_nu_blocheaza(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-functie']")
    ex.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    ex.locator("textarea").fill("return 1 +")
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-mesaj-test")).to_contain_text("SyntaxError", timeout=TIMP_PYTHON)
    assert rezolvat(page, "t-functie") is None
    assert page.evaluate("window.lectia2.stare.ia('functii')")["rezultat_lunar"]["trecut"] is False


def test_indiciile_apar_pe_rand(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-functie']")
    assert ex.locator(".ex-indicii li").count() == 0
    buton = ex.locator(".ex-indiciu")
    expect(buton).to_have_text("Arată un indiciu")
    buton.click()
    expect(ex.locator(".ex-indicii li")).to_have_text(["Primul indiciu."])
    buton.click()
    expect(ex.locator(".ex-indicii li")).to_have_text(["Primul indiciu.", "Al doilea indiciu."])
    buton.click()
    expect(ex.locator(".ex-indicii li")).to_have_count(3)
    expect(buton).to_be_hidden()
    # numarul indiciilor aratate se pastreaza
    page.reload()
    page.wait_for_function("window.gata === true", timeout=10_000)
    expect(page.locator("[data-id='t-functie'] .ex-indicii li")).to_have_count(3)


def test_grafic_canale_arata_imaginea_dupa_teste(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-grafic']")
    ex.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    # grafic_canale foloseste venit_pe_canal: se salveaza intai functia lui, ca in lectie
    page.evaluate(
        "(c) => window.lectia2.stare.pune('functii', {venit_pe_canal: {corp: c, doc: '', trecut: true}})",
        corp_solutie("venit_pe_canal"),
    )
    ex.locator("textarea").fill(corp_solutie("grafic_canale"))
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-fb")).to_contain_text("Corect", timeout=TIMP_PYTHON)
    imagine = ex.locator(".ex-imagini img")
    expect(imagine).to_have_count(1, timeout=TIMP_PYTHON)
    assert imagine.get_attribute("src").startswith("data:image/png;base64,")
    # corp care nu deseneaza: fara imagine
    ex.locator("textarea").fill("return None")
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-fb")).to_contain_text("din", timeout=TIMP_PYTHON)
    expect(ex.locator(".ex-imagini img")).to_have_count(0)


def test_functie_cu_config_stricat_este_marcata_ca_eroare(page, pagina_python):
    deschide_python(page, pagina_python)
    # exercitiul stricat se monteaza din test, ca sa nu poarte eroarea de consola pe pagina comuna
    page.evaluate(
        """async () => {
          const { monteazaTot } = await import('/lectia-2/assets/js/exercitii.js');
          const d = document.createElement('div');
          d.className = 'ex'; d.dataset.tip = 'functie'; d.dataset.id = 't-functie-rea';
          d.innerHTML = '<script type="application/json">{"functie":"rezultat_lunar","indicii":["doar unul"]}<\\/script>';
          document.querySelector('main').append(d);
          monteazaTot(document, { stare: window.lectia2.stare, python: window.py });
        }"""
    )
    ex = page.locator("[data-id='t-functie-rea']")
    expect(ex).to_have_class("ex ex-eroare")
    expect(ex).to_contain_text("nu s-a putut încărca")
    assert page.locator("[data-id='t-functie'].montat").count() == 1


# ---------- Lectia 2: deschiderea si actele 1 la 3 ----------


def test_ecranele_exista_in_ordine(page, site):
    page.goto(site)
    acte = page.evaluate(
        "[...document.querySelectorAll('main .screen')].map(s => [s.dataset.id, s.dataset.act, s.dataset.actNume])"
    )
    assert [a[0] for a in acte[: len(ECRANE)]] == ECRANE
    nume_act = {
        "0": "Deschidere", "1": "Valori", "2": "Decizii și repetiții", "3": "Tabelul",
        "4": "Funcții", "5": "Grafice",
    }
    prefix = {"d": "0", "a1": "1", "a2": "2", "a3": "3", "a4": "4", "a5": "5"}
    for id_, act, nume in acte[: len(ECRANE)]:
        assert act == prefix[id_.split("-")[0]], id_
        assert nume == nume_act[act], id_


DOCSTRINGURI = {
    "rezultat_lunar": "Rezultatul unei luni: contribuția ei minus costurile fixe, rotunjit la 2 zecimale.",
    "venit_pe_canal": "Venitul fiecărui canal într-o lună, sortat de la cel mai mare la cel mai mic.",
    "rata_conversie": "Câte comenzi vin la 100 de vizite pentru un canal, pe o lună sau pe toate.",
}


def _rezolva(ex):
    """Da raspunsul corect prin interfata, dupa configul exercitiului."""
    tip = ex.get_attribute("data-tip")
    cfg = json.loads(ex.locator("script[type='application/json']").text_content())
    if tip == "alegere":
        ex.locator(f".opt[data-i='{cfg['corect']}']").click()
    elif tip == "glisor":
        ex.locator("input[type=range]").first.fill("80")
    elif tip == "cosuri":
        for k, c in enumerate(cfg["cartonase"]):
            ex.locator(f".carton[data-k='{k}']").click()
            ex.locator(f".cos[data-cos='{c['cos']}']").click()
        ex.locator(".ex-verifica").click()
    elif tip == "click":
        corect = cfg["corect"]
        corect = corect[0] if isinstance(corect, list) else corect
        ex.locator(f"[data-tinta='{corect}']").click()
    elif tip == "gol":
        for i, g in enumerate(cfg["goluri"]):
            k = cfg["piese"].index(g["acceptate"][0])
            ex.locator(f".piesa[data-k='{k}']").click()
            ex.locator(f".gol[data-i='{i}']").click()
        ex.locator(".ex-verifica").click()
    elif tip == "pas":
        urmator = ex.locator(".ex-urmator")
        while urmator.is_enabled():
            urmator.click()
    elif tip == "constructor":
        for nume, valoare in cfg["corect"].items():
            ex.locator(f"select[data-nume='{nume}']").select_option(valoare)
        ex.locator(".ex-ruleaza").click()
    elif tip == "cod":
        ex.locator(".ex-ruleaza").click()
    elif tip == "ordine":
        dorit = [cfg["linii"][k] for k in cfg["acceptate"][0]]
        for pos, text in enumerate(dorit):
            curente = ex.locator(".linie").all_text_contents()
            if curente[pos] != text:
                ex.locator(f".linie[data-k='{curente.index(text)}']").click()
                ex.locator(f".linie[data-k='{pos}']").click()
        ex.locator(".ex-verifica").click()
    elif tip == "potrivire":
        for i, j in enumerate(cfg["potriviri"]):
            ex.locator(f".p-stanga[data-i='{i}']").click()
            ex.locator(f".p-dreapta[data-i='{j}']").click()
        ex.locator(".ex-verifica").click()
    elif tip == "functie":
        ex.locator("textarea.ex-editor").fill(corp_solutie(cfg["functie"]))
        ex.locator(".ex-ruleaza").click()
    elif tip == "docstring":
        for f in cfg["functii"]:
            ex.locator(f"textarea[data-nume='{f['nume']}']").fill(DOCSTRINGURI[f["nume"]])
        ex.locator(".ex-verifica").click()
    else:
        raise AssertionError(f"tip neacoperit: {tip}")
    expect(ex).to_have_class(re.compile(r"\brezolvat\b"))


def test_actele_1_3_se_pot_parcurge_cu_raspunsurile_corecte(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.set_default_timeout(TIMP_PYTHON)
    for id_ in ECRANE_1:
        assert ecran_vizibil(page) == [id_]
        ecran = page.locator(f"main .screen[data-id='{id_}']")
        exercitii = ecran.locator(".ex[data-tip]")
        for i in range(exercitii.count()):
            _rezolva(exercitii.nth(i))
        if id_ == "a2-gol":
            expect(ecran.locator(".ex-stdout")).to_have_text("8")
        if id_ == "a3-constructor":
            text = ecran.locator(".ex-stdout").last.inner_text()
            assert "18088.0" in text and "6758.05" in text and "10203.09" in text
        if id_ != ECRANE_1[-1]:
            page.click("#bInainte")
    page.reload()
    rezolvate = page.evaluate("Object.keys(window.lectia2.stare.ia('rezolvate', {}))")
    assert "a3-constructor" in rezolvate and "a1-cosuri" in rezolvate


def test_fiecare_ecran_de_exercitiu_are_cel_putin_unul(page, site):
    page.goto(site)
    nr = page.evaluate(
        "[...document.querySelectorAll('main .screen')].map(s => s.querySelectorAll('.ex[data-tip]').length)"
    )
    assert nr[0] == 0  # d-rol
    assert all(n >= 1 for n in nr[1 : len(ECRANE)])


def test_cod_stricat_dupa_trecere_si_nerulat_nu_rupe_camara(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-functie']")
    ex.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    editor = ex.locator("textarea")
    editor.fill(corp_solutie("rezultat_lunar"))
    ex.get_by_role("button", name="Rulează testele").click()
    expect(ex.locator(".ex-test.ok")).to_have_count(3, timeout=TIMP_PYTHON)
    assert page.evaluate("window.lectia2.stare.ia('functii').rezultat_lunar.trecut") is True
    # editare in cod stricat, fara rerulare (change se declanseaza la pierderea focusului)
    editor.fill("return 1 +")
    editor.blur()
    page.reload()
    page.wait_for_function("window.gata === true", timeout=10_000)
    salvat = page.evaluate("window.lectia2.stare.ia('functii').rezultat_lunar")
    assert salvat["corp"] == "return 1 +"
    assert salvat["trecut"] is False
    page.locator("[data-id='t-functie']").get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    sablon = SABLON.read_text(encoding="utf-8")
    camara = in_pagina(
        page,
        "const m = await import('/lectia-2/assets/js/camara.js');"
        "return m.compuneCamara(a.sablon, window.lectia2.stare.ia('functii'), {doarTrecute: true});",
        {"sablon": sablon},
    )
    assert 'raise NotImplementedError("rezultat_lunar nu este terminată")' in camara
    assert "# Încercarea ta, neterminată:\n    # return 1 +" in camara
    r = ruleaza_testele(page, camara, "venit_pe_canal")
    assert all("SyntaxError" not in t["mesaj"] for t in r["teste"])
    assert all("nu este terminată" in t["mesaj"] for t in r["teste"])


# ---------- Lectia 2: actele 4 si 5 ----------


def _porneste_de_la(page, site, ecran):
    """Deschide pagina curata, direct pe un ecran, fara a parcurge ecranele dinainte."""
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.evaluate("(e) => localStorage.setItem('lectia2.v1', JSON.stringify({ecran: e}))", ecran)
    page.reload()
    page.set_default_timeout(TIMP_PYTHON)
    assert ecran_vizibil(page) == [ecran]


def test_actele_4_5_se_pot_parcurge(page, site):
    erori = []
    page.on("pageerror", lambda e: erori.append(str(e)))
    _porneste_de_la(page, site, ECRANE_2[0])
    for id_ in ECRANE_2:
        assert ecran_vizibil(page) == [id_]
        ecran = page.locator(f"main .screen[data-id='{id_}']")
        exercitii = ecran.locator(".ex[data-tip]")
        assert exercitii.count() >= 1
        for i in range(exercitii.count()):
            _rezolva(exercitii.nth(i))
        expect(ecran.locator(".dupa")).to_be_visible()
        if id_ == "a4-f1":
            expect(ecran.locator(".ex-test.ok")).to_have_count(3)
        if id_ in ("a5-gol-bare", "a5-axa"):
            expect(ecran.locator(".ex-imagini img").last).to_be_visible()
        if id_ != ECRANE_2[-1]:
            page.click("#bInainte")
    stare = page.evaluate("window.lectia2.stare.ia('functii')")
    for nume in ("rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"):
        assert stare[nume]["trecut"] is True, nume
    # docstring-urile studentului sunt in stare si in camara.py compus
    for nume, text in DOCSTRINGURI.items():
        assert stare[nume]["doc"] == text
    sablon = SABLON.read_text(encoding="utf-8")
    camara = in_pagina(
        page,
        "const m = await import('/assets/js/camara.js');"
        "return m.compuneCamara(a.sablon, window.lectia2.stare.ia('functii'), {doarTrecute: true});",
        {"sablon": sablon},
    )
    for text in DOCSTRINGURI.values():
        assert f'"""{text}"""' in camara
    # dupa reincarcare, editorul arata docstring-ul studentului, nu pe cel din sablon
    page.reload()
    page.keyboard.press("Home")
    for _ in range(ECRANE.index("a4-f3")):
        page.keyboard.press("ArrowRight")
    assert ecran_vizibil(page) == ["a4-f3"]
    expect(page.locator("[data-id='a4-f3'] .ex-semnatura")).to_contain_text(DOCSTRINGURI["rata_conversie"])
    assert erori == []


def test_capcana_mediei_arata_mesajul_testului(page, site):
    _porneste_de_la(page, site, "a4-f3")
    ex = page.locator("main .screen[data-id='a4-f3'] .ex[data-tip='functie']")
    ex.locator("textarea.ex-editor").fill(
        'canale = sorted(df["canal"].unique())\n'
        "if canal not in canale:\n"
        "    raise ValueError(f\"Canal necunoscut: {canal!r}. Canale valide: {', '.join(canale)}\")\n"
        'selectie = df[df["canal"] == canal]\n'
        "if luna is not None:\n"
        '    selectie = selectie[selectie["luna"] == luna]\n'
        'return round((selectie["comenzi"] / selectie["vizite"] * 100).mean(), 2)'
    )
    ex.locator(".ex-ruleaza").click()
    picat = ex.locator(".ex-test.bad")
    expect(picat).to_have_count(1)
    expect(picat).to_contain_text("nu media ratelor")
    expect(ex.locator(".ex-mesaj-test")).to_be_visible()
    assert ex.locator(".ex-mesaj-test").inner_text().strip() != ""
    assert rezolvat(page, "a4-f3") is None
    # al doilea indiciu numeste capcana
    ex.locator(".ex-indiciu").click()
    ex.locator(".ex-indiciu").click()
    expect(ex.locator(".ex-indicii li").nth(1)).to_contain_text("totaluri")


def test_docstring_gol_nu_se_accepta(page, site):
    _porneste_de_la(page, site, "a4-docstring")
    ex = page.locator("main .screen[data-id='a4-docstring'] .ex[data-tip='docstring']")
    ex.locator(".ex-verifica").click()
    expect(ex.locator(".ex-fb")).to_contain_text("docstring")
    assert rezolvat(page, ex.get_attribute("data-id")) is None
    assert page.evaluate("window.lectia2.stare.ia('functii')") is None


def test_editare_in_timpul_rularii_nu_marcheaza_textul_nou_ca_trecut(page, pagina_python):
    deschide_python(page, pagina_python)
    ex = page.locator("[data-id='t-functie']")
    ex.get_by_role("button", name="Pornește Python").click()
    asteapta_python(page)
    # rezultatul testelor soseste tarziu, ca studentul sa apuce sa editeze
    page.evaluate(
        "const o = window.py.testeaza.bind(window.py);"
        "window.py.testeaza = async (...a) => { const r = await o(...a);"
        " await new Promise((x) => setTimeout(x, 1500)); return r; };"
    )
    editor = ex.locator("textarea")
    editor.fill(corp_solutie("rezultat_lunar"))
    ex.get_by_role("button", name="Rulează testele").click()
    editor.fill("return 1 +")
    editor.blur()
    expect(ex.locator(".ex-test.ok")).to_have_count(3, timeout=TIMP_PYTHON)
    salvat = page.evaluate("window.lectia2.stare.ia('functii').rezultat_lunar")
    assert salvat["corp"] == "return 1 +"
    assert salvat["trecut"] is False


# ---------- Lectia 2: predarea ----------

RADACINA_REPO = PAGINA.parent
PYTHON_DEV = RADACINA_REPO / ".venv-dev" / "bin" / "python"
SOLUTII_JSON = Path(__file__).resolve().parent / "js" / "camara_solutii.json"


def _porneste_cu_functii(page, site, ecran, functii):
    """Pagina curata, pe `ecran`, cu functiile date in stare (nume -> {corp, doc, trecut})."""
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.evaluate(
        "([e, f]) => localStorage.setItem('lectia2.v1', JSON.stringify({ecran: e, functii: f}))",
        [ecran, functii],
    )
    page.reload()
    assert ecran_vizibil(page) == [ecran]


def _toate_trecute():
    return json.loads(SOLUTII_JSON.read_text(encoding="utf-8"))


def _descarca_si_dezarhiveaza(page, buton, tmp_path):
    import zipfile

    with page.expect_download() as d:
        buton.click()
    arhiva = tmp_path / "descarcat.zip"
    d.value.save_as(arhiva)
    assert d.value.suggested_filename == "camara-lectia-2.zip"
    with zipfile.ZipFile(arhiva) as z:
        assert z.testzip() is None
        nume = z.namelist()
        assert all(n.startswith("camara-lectia-2/") and "\\" not in n for n in nume)
        z.extractall(tmp_path / "extras")
    return nume, tmp_path / "extras" / "camara-lectia-2"


def _ruleaza(cmd, cwd):
    import subprocess

    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def test_arhiva_descarcata_trece_testele_local(page, site, tmp_path):
    _porneste_cu_functii(page, site, "p-predare", _toate_trecute())
    for n in ("rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"):
        expect(page.locator(f"#pr-lista li[data-nume='{n}']")).to_have_attribute("data-stare", "terminata")
    nume, folder = _descarca_si_dezarhiveaza(page, page.locator("#pr-arhiva"), tmp_path)
    assert "camara-lectia-2/camara.py" in nume
    assert "camara-lectia-2/camara_sablon.py" not in nume
    assert "camara-lectia-2/continut.json" not in nume
    assert (folder / "AGENTS.md").exists()
    assert not (folder / "camara_sablon.py").exists()
    r = _ruleaza([str(PYTHON_DEV), "-m", "pytest", "teste", "-q", "-p", "no:cacheprovider"], folder)
    assert r.returncode == 0, r.stdout + r.stderr


def test_arhiva_cu_o_functie_neterminata_se_importa(page, site, tmp_path):
    functii = _toate_trecute()
    functii["rata_conversie"] = {"corp": "return 1 +", "doc": "", "trecut": False}
    _porneste_cu_functii(page, site, "p-predare", functii)
    stari = page.evaluate(
        "[...document.querySelectorAll('#pr-lista li')].map(li => [li.dataset.nume, li.dataset.stare])"
    )
    assert dict(stari) == {
        "rezultat_lunar": "terminata", "venit_pe_canal": "terminata",
        "rata_conversie": "neterminata", "grafic_canale": "terminata",
    }
    assert page.locator("#pr-lista .pr-gata").count() == 3
    assert "✘" in page.locator("#pr-lista li[data-nume='rata_conversie']").inner_text()
    _, folder = _descarca_si_dezarhiveaza(page, page.locator("#pr-arhiva"), tmp_path)
    r = _ruleaza([str(PYTHON_DEV), "-c", "import camara"], folder)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "return 1 +" in (folder / "camara.py").read_text(encoding="utf-8")


def test_mesajul_copiat_contine_functiile_studentului(page, site):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    functii = _toate_trecute()
    functii["rezultat_lunar"]["corp"] = "# corpul meu unic\n" + functii["rezultat_lunar"]["corp"]
    functii["grafic_canale"] = {"corp": "return None", "doc": "", "trecut": False}
    _porneste_cu_functii(page, site, "p-predare", functii)
    page.locator("#pr-mesaj").click()
    expect(page.locator("#pr-fb-mesaj")).to_contain_text("Copiat")
    text = page.evaluate("navigator.clipboard.readText()")
    assert site + "pachet.zip" in text
    assert "# corpul meu unic" in text
    assert "grafic_canale" in text and "neterminat" in text
    assert "def rezultat_lunar" in text
    assert text.index("descarcă") < text.index("camara.py") < text.index("requirements.txt") < text.index("testele")
    assert page.locator("#pr-text").is_hidden()


def test_mesajul_este_gata_la_click_si_se_copiaza_fara_retea(page, site):
    """Mesajul se construieste la afisarea slide-ului: click-ul cheama writeText cu un sir gata (Safari cere gestul)."""
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    _porneste_cu_functii(page, site, "p-predare", _toate_trecute())
    expect(page.locator("#pr-mesaj")).to_have_attribute("data-gata", "da")
    page.route("**/pachet/**", lambda route: route.abort())
    page.evaluate(
        """() => {
            const original = navigator.clipboard.writeText.bind(navigator.clipboard);
            window.__scrieri = [];
            navigator.clipboard.writeText = (t) => { window.__scrieri.push(typeof t === 'string' ? t.length : -1); return original(t); };
            document.getElementById('pr-mesaj').addEventListener('click', () => { window.__dupaClick = window.__scrieri.length; });
        }"""
    )
    page.locator("#pr-mesaj").click()
    # scrierea s-a facut in acelasi apel sincron cu click-ul, nu dupa vreun await
    assert page.evaluate("window.__dupaClick") == 1
    expect(page.locator("#pr-fb-mesaj")).to_contain_text("Copiat")
    assert site + "pachet.zip" in page.evaluate("navigator.clipboard.readText()")


def test_mesajul_se_reface_cand_se_schimba_functiile(page, site):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    functii = _toate_trecute()
    functii["rata_conversie"] = {"corp": "return None", "doc": "", "trecut": False}
    _porneste_cu_functii(page, site, "p-predare", functii)
    expect(page.locator("#pr-mesaj")).to_have_attribute("data-gata", "da")
    nou = dict(functii)
    nou["rata_conversie"] = {"corp": "# corp nou al studentului\nreturn 42", "doc": "Rata.", "trecut": True}
    page.evaluate("(f) => window.lectia2.stare.pune('functii', f)", nou)
    expect(page.locator("#pr-mesaj")).to_have_attribute("data-gata", "da")
    page.locator("#pr-mesaj").click()
    expect(page.locator("#pr-fb-mesaj")).to_contain_text("Copiat")
    text = page.evaluate("navigator.clipboard.readText()")
    linii = text.splitlines()
    assert any(l.strip() == "# corp nou al studentului" for l in linii)
    assert "rata_conversie" in text and "return 42" in text
    assert not any("return 42" in l and l.lstrip().startswith("#") for l in linii)


def test_arhiva_aduce_sablonul_o_singura_data(page, site):
    _porneste_cu_functii(page, site, "p-predare", _toate_trecute())
    expect(page.locator("#pr-mesaj")).to_have_attribute("data-gata", "da")
    cereri = []
    page.on("request", lambda r: cereri.append(r.url) if r.url.endswith("camara_sablon.py") else None)
    with page.expect_download():
        page.locator("#pr-arhiva").click()
    expect(page.locator("#pr-fb-arhiva")).to_contain_text("descărcată")
    assert len(cereri) == 1, cereri


def test_mesajul_fara_clipboard_apare_intr_o_zona_selectabila(page, site):
    _porneste_cu_functii(page, site, "p-predare", _toate_trecute())
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true})")
    page.locator("#pr-mesaj").click()
    zona = page.locator("#pr-text")
    expect(zona).to_be_visible()
    assert site + "pachet.zip" in zona.input_value()
    expect(page.locator("#pr-fb-mesaj")).to_contain_text("Ctrl+C")
    # clipboard care refuza
    page.evaluate(
        "Object.defineProperty(navigator, 'clipboard', {value: {writeText: () => Promise.reject(new Error('refuzat'))}, configurable: true})"
    )
    page.evaluate("document.getElementById('pr-text').hidden = true")
    page.locator("#pr-mesaj").click()
    expect(zona).to_be_visible()


def test_arhiva_nu_se_produce_cand_un_fisier_lipseste_iar_reincercarea_merge(page, site):
    _porneste_cu_functii(page, site, "p-predare", _toate_trecute())
    blocat = {"da": True}
    page.route(
        "**/pachet/date/camara_saptamanal.csv",
        lambda route: route.abort() if blocat["da"] else route.continue_(),
    )
    descarcari = []
    page.on("download", lambda d: descarcari.append(d))
    page.locator("#pr-arhiva").click()
    expect(page.locator("#pr-fb-arhiva")).to_contain_text("Nu s-au putut aduce")
    assert descarcari == []
    blocat["da"] = False
    with page.expect_download():
        page.locator("#pr-fb-arhiva button").click()
    expect(page.locator("#pr-fb-arhiva")).to_contain_text("descărcată")
    assert page.locator("#pr-arhiva").is_enabled()


def test_butonul_din_meniu_apare_de_la_actul_4(page, site, tmp_path):
    _porneste_cu_functii(page, site, "a3-constructor", _toate_trecute())
    page.click("#tMeniu")
    expect(page.locator("#bDescarca")).to_be_hidden()
    page.click("#tMeniu")
    page.click("#tCuprins")
    page.locator("#cuprins button[data-id='a4-f1']").click()
    page.click("#tMeniu")
    expect(page.locator("#bDescarca")).to_be_visible()
    nume, _ = _descarca_si_dezarhiveaza(page, page.locator("#bDescarca"), tmp_path)
    assert "camara-lectia-2/camara.py" in nume


def test_ecranul_pornire_are_pasii_de_copiat(page, site):
    _porneste_cu_functii(page, site, "p-pornire", _toate_trecute())
    ecran = page.locator("main .screen[data-id='p-pornire']")
    assert ecran.locator(".ex[data-tip='copiere']").count() == 6
    assert ecran.get_attribute("data-act") == "6"
    win = json.loads(ecran.locator(".ex[data-id='p-pornire-win-folder'] script").text_content())
    assert win["text"] == "cd $HOME\\Downloads\\camara-lectia-2; if (Test-Path camara-lectia-2) { cd camara-lectia-2 }"
    # linia de la sfarsit se vede de la inceput, fara sa bifezi pasii altui sistem de operare
    assert ecran.locator(".dupa").count() == 0
    assert ecran.locator("p.lede", has_text="Pi citește AGENTS.md").is_visible()


def test_ecranul_pornire_spune_cum_reporneste_pi_in_folderul_corect(page, site):
    _porneste_cu_functii(page, site, "p-pornire", _toate_trecute())
    text = page.locator("main .screen[data-id='p-pornire']").inner_text()
    assert "ieși din Pi" in text and "pornește din nou" in text


def test_ecranul_pornire_are_blocul_pentru_functii_neterminate(page, site):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    ecran = _la_ecran(page, site, "p-pornire")
    bloc = ecran.locator(".pornire-neterminate")
    assert bloc.is_visible()
    assert "Ai funcții neterminate?" in bloc.inner_text()
    ex = bloc.locator(".ex[data-tip='copiere']")
    cfg = json.loads(ex.locator("script[type='application/json']").text_content())
    ex.locator(".ex-copiaza").click()
    expect(ex.locator(".ex-fb")).to_contain_text("Copiat")
    text = page.evaluate("navigator.clipboard.readText()")
    assert text == cfg["text"]
    assert "camara.py" in text and "teste/" in text
    assert "nu modifica testele" in text.lower()
    assert "trec deja" in text


# ---------- Lectia 2: misiunile cu Pi, incheierea si notele ----------

ECRANE_PREDARE = ["p-predare", "p-pornire"]
ECRANE_PI = ["m-ghiceste", "m-intreaba", "m-saboteaza", "m-deleaga", "m-construieste"]
ECRANE_TOATE = ECRANE + ECRANE_PREDARE + ECRANE_PI + ["i-retine"]


def test_toate_ecranele_exista_in_ordinea_din_plan(page, site):
    page.goto(site)
    acte = page.evaluate(
        "[...document.querySelectorAll('main .screen')].map(s => [s.dataset.id, s.dataset.act, s.dataset.actNume])"
    )
    assert [a[0] for a in acte] == ECRANE_TOATE
    ultimele = {a[0]: (a[1], a[2]) for a in acte[len(ECRANE):]}
    for id_ in ECRANE_PREDARE:
        assert ultimele[id_] == ("6", "Predare")
    for id_ in ECRANE_PI:
        assert ultimele[id_] == ("7", "Pi")
    assert ultimele["i-retine"] == ("8", "Încheiere")


def _la_ecran(page, site, id_):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.keyboard.press("o")
    page.click(f"#cuprins button[data-id='{id_}']")
    assert ecran_vizibil(page) == [id_]
    return page.locator(f"main .screen[data-id='{id_}']")


def test_textele_de_copiat_ajung_in_clipboard(page, site):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    de_copiat = {}
    for id_ in ["m-intreaba", "m-saboteaza", "m-deleaga", "m-construieste"]:
        ecran = _la_ecran(page, site, id_)
        exercitii = ecran.locator(".ex[data-tip='copiere']")
        assert exercitii.count() >= 1, id_
        for k in range(exercitii.count()):
            ex = exercitii.nth(k)
            cfg = json.loads(ex.locator("script[type='application/json']").text_content())
            ex.locator(".ex-copiaza").click()
            expect(ex.locator(".ex-fb")).to_contain_text("Copiat")
            text = page.evaluate("navigator.clipboard.readText()")
            assert text == cfg["text"]
            de_copiat.setdefault(id_, []).append(text)
    assert "noiembrie" in de_copiat["m-intreaba"][0]
    assert any("media ratelor săptămânale" in t and "rata_conversie" in t for t in de_copiat["m-saboteaza"])
    assert any("teste" in t for t in de_copiat["m-saboteaza"][2:])
    assert any("cost_pe_comanda(df, canal, luna)" in t for t in de_copiat["m-deleaga"])
    assert not any("58.74" in t for t in de_copiat["m-deleaga"])
    assert not any("calculată de mine" in t for t in de_copiat["m-deleaga"])
    assert "Nu rula încă testele" in de_copiat["m-saboteaza"][0]
    deleaga = page.locator("main .screen[data-id='m-deleaga']")
    page.keyboard.press("o")
    page.click("#cuprins button[data-id='m-deleaga']")
    assert re.search(r"înlocuiește\s+___\s+cu valoarea", deleaga.inner_text())
    assert any("grafice/dashboard.html" in t and "plotly" in t for t in de_copiat["m-construieste"])


def test_cifrele_din_misiuni_vin_din_date(page, site):
    sabotaj = _la_ecran(page, site, "m-saboteaza").inner_text()
    assert "1,82" in sabotaj and "1,87" in sabotaj
    assert "test_rata_conversie__toate_lunile" in sabotaj
    deleaga = _la_ecran(page, site, "m-deleaga").inner_text()
    assert "58,74" in deleaga and "16.800" in deleaga and "286" in deleaga
    assert "59,44" not in deleaga and "17.000" not in deleaga


def test_ghiceste_apelul_cu_feedback_pentru_fiecare_varianta_gresita(page, site):
    ecran = _la_ecran(page, site, "m-ghiceste")
    cfg = json.loads(ecran.locator("script[type='application/json']").first.text_content())
    assert "rezultat_lunar" in cfg["variante"][cfg["corect"]]
    gresite = [i for i in range(len(cfg["variante"])) if i != cfg["corect"]]
    assert sorted(int(k) for k in cfg["feedback"]) == gresite
    for i in gresite:
        ecran.locator(f".opt[data-i='{i}']").click()
        expect(ecran.locator(".ex-fb")).to_contain_text(cfg["feedback"][str(i)])
    ecran.locator(f".opt[data-i='{cfg['corect']}']").click()
    expect(ecran.locator(".ex")).to_have_class(re.compile(r"\brezolvat\b"))
    text = ecran.inner_text()
    assert "jurnal.html" in text
    assert "alt apel" in text or "altfel" in text


def test_lista_de_verificare_se_bifeaza(page, site):
    ecran = _la_ecran(page, site, "m-construieste")
    bife = ecran.locator(".lista-verif input[type='checkbox']")
    assert bife.count() >= 6
    bife.first.check()
    assert bife.first.is_checked()


def test_ecranul_final_trimite_la_capitolele_8_si_9(page, site):
    text = _la_ecran(page, site, "i-retine").inner_text()
    assert "Capitolul 8" in text and "Capitolul 9" in text
    assert "funcțiile" in text and "descrierile" in text


def test_notele_profesorului_se_deschid(page, site):
    ecran = _la_ecran(page, site, "m-saboteaza")
    assert page.locator("#sertar").is_hidden()
    page.keyboard.press("n")
    sertar = page.locator("#sertar")
    expect(sertar).to_be_visible()
    for titlu in ["Cum conduci", "Întrebări pentru discuție", "Ipoteze și limite"]:
        expect(sertar.locator(".nota:visible h4", has_text=titlu)).to_be_visible()
    vizibile = sertar.locator(".nota:visible")
    assert vizibile.count() == 1 and vizibile.first.get_attribute("data-act") == "7"
    text = vizibile.first.inner_text()
    assert "perechi" in text and "proiector" in text
    # nota urmeaza ecranul curent
    page.keyboard.press("n")
    expect(sertar).to_be_hidden()
    page.keyboard.press("o")
    page.click("#cuprins button[data-id='a3-coloana']")
    page.click("#tNote")
    assert sertar.locator(".nota:visible").first.get_attribute("data-act") == "3"
    assert ecran.is_hidden()


def test_duratele_din_note_insumeaza_90(page, site):
    page.goto(site)
    minute = page.evaluate(
        "[...document.querySelectorAll('#note-continut .nota')].map(n => [n.dataset.act, Number(n.dataset.minute)])"
    )
    assert [m[0] for m in minute] == [str(i) for i in range(9)]
    assert [m[1] for m in minute] == [5, 8, 10, 15, 17, 12, 5, 15, 3]
    assert sum(m[1] for m in minute) == 90
