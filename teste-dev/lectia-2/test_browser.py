from pathlib import Path

EM = chr(0x2014)
EN = chr(0x2013)
PAGINA = Path(__file__).resolve().parents[2] / "lectia-2"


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
    assert ecran_vizibil(page) == ["proba-1"]
    assert page.locator("#bInapoi").is_disabled()


def test_revine_la_acelasi_ecran_dupa_reincarcare(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.click("#bInainte")
    page.click("#bInainte")
    assert ecran_vizibil(page) == ["proba-3"]
    page.reload()
    assert ecran_vizibil(page) == ["proba-3"]
    assert page.locator("#bInainte").is_disabled()


def test_sagetile_si_cuprinsul_schimba_ecranul(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.keyboard.press("ArrowRight")
    assert ecran_vizibil(page) == ["proba-2"]
    page.keyboard.press("ArrowLeft")
    assert ecran_vizibil(page) == ["proba-1"]
    page.keyboard.press("End")
    assert ecran_vizibil(page) == ["proba-3"]
    page.keyboard.press("o")
    assert page.locator("#peste").is_visible()
    page.click("#cuprins button[data-id='proba-2']")
    assert not page.locator("#peste").is_visible()
    assert ecran_vizibil(page) == ["proba-2"]


def test_id_salvat_necunoscut_cade_pe_primul_ecran(page, site):
    page.goto(site)
    page.evaluate("localStorage.setItem('lectia2.v1', JSON.stringify({ecran: 'nu-exista'}))")
    page.reload()
    assert ecran_vizibil(page) == ["proba-1"]


def test_stergerea_progresului_goleste_starea(page, site):
    page.goto(site)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.click("#bInainte")
    page.evaluate("window.lectia2.stare.pune('rezolvate', {a: true})")
    assert page.evaluate("JSON.parse(localStorage.getItem('lectia2.v1')).rezolvate.a") is True
    page.click("#tMeniu")
    page.click("#bReset")
    assert ecran_vizibil(page) == ["proba-1"]
    salvat = page.evaluate("JSON.parse(localStorage.getItem('lectia2.v1'))")
    assert salvat == {"ecran": "proba-1"}
    assert page.evaluate("window.lectia2.stare.ia('rezolvate')") is None


def test_porneste_si_navigheaza_cand_localstorage_arunca(page, site):
    erori = []
    page.on("pageerror", lambda e: erori.append(str(e)))
    page.add_init_script(
        "Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('blocat', 'SecurityError'); }});"
    )
    page.goto(site)
    assert ecran_vizibil(page) == ["proba-1"]
    page.click("#bInainte")
    assert ecran_vizibil(page) == ["proba-2"]
    page.keyboard.press("ArrowRight")
    assert ecran_vizibil(page) == ["proba-3"]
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
