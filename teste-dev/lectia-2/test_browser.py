from pathlib import Path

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
    page.click("#tMeniu")
    page.click("#bReset")
    assert ecran_vizibil(page) == ["proba-1"]
    assert page.evaluate("JSON.parse(localStorage.getItem('lectia2.v1')).ecran") == "proba-1"


def test_fara_erori_in_consola(page, site):
    erori = []
    page.on("console", lambda m: erori.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: erori.append(str(e)))
    page.goto(site)
    page.wait_for_load_state("networkidle")
    assert erori == []


def test_fara_liniuta_de_dialog_in_pagina():
    fisiere = [PAGINA / "index.html", PAGINA / "assets" / "stil.css"]
    fisiere += sorted((PAGINA / "assets" / "js").glob("*.js"))
    assert len(fisiere) >= 5
    for f in fisiere:
        text = f.read_text(encoding="utf-8")
        assert "—" not in text, f"em dash in {f.name}"
        assert "–" not in text, f"en dash in {f.name}"
