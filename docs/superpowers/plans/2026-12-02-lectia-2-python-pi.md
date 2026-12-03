# Lecția 2 (Python și Pi) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** O prezentare interactivă statică, `lectia-2/`, în care studentul urcă de la gesturi la patru funcții Python rulate în browser, apoi își duce funcțiile la agentul Pi prin arhivă sau printr-un mesaj de copiat.

**Architecture:** Pagină statică fără server și fără pas de build: `index.html` cu ecrane ca în Lecția 1, module JavaScript ES simple, Python rulat în browser cu Pyodide într-un Web Worker. Un folder `pachet/` conține tot ce pleacă la student (reguli pentru Pi, jurnal de apeluri, teste, date); pagina îi adaugă `camara.py` compus din funcțiile studentului.

**Tech Stack:** HTML, CSS, JavaScript (module ES, fără framework), Pyodide (pandas, matplotlib), Python 3.11+ local (pandas, matplotlib, plotly, pytest), `node --test` pentru logica JS, pytest și Playwright pentru Python și probe în browser.

**Spec:** `docs/superpowers/specs/2026-12-02-lectia-2-python-pi-design.md`

## Global Constraints

- Nicio resursă încărcată de pe alt domeniu: fără CDN, fără fonturi externe. Lecția 1 folosește Google Fonts; Lecția 2 își găzduiește fonturile în `lectia-2/assets/fonturi/`.
- Găzduire statică. Niciun cod pe server, niciun pas de build la publicare. Tot ce e în `lectia-2/` se servește ca atare.
- Text în română. Fără liniuță de dialog (caracterele U+2014 și U+2013) în niciun fișier.
- Python local minim 3.11. Windows și macOS.
- Date: `suport-curs/date/camara_saptamanal.csv` copiat neschimbat. 48 de rânduri, coloane `saptamana, luna, canal, vizite, comenzi, venit, marja_bruta, cost_marketing, cost_ambalare_livrare, contributie`. Canale: `Căutare, Direct, Email, Reclame`. Luni: `septembrie, octombrie, noiembrie`.
- `COSTURI_FIXE_LUNA = 10_000`. Rezultat: septembrie 18088.0, octombrie 10203.09, noiembrie 6758.05.
- Numele funcțiilor studentului, exact: `rezultat_lunar`, `venit_pe_canal`, `rata_conversie`, `grafic_canale`.
- matplotlib în pagină. plotly doar local, în partea cu Pi. Fără seaborn.
- Fără date personale ale studenților în vreun fișier.
- Cod de dezvoltare (teste, soluții, scripturi) stă în afara `lectia-2/`, în `teste-dev/lectia-2/` și `scripts/`.
- Mesaje de commit în engleză, ca în istoricul depozitului.

## Review Focus

1. **Buclă infinită în codul studentului.** Pagina nu îngheață: execuția se oprește după 10 secunde cu mesaj în română, iar următoarea rulare merge. (Task 6)
2. **Funcție neterminată sau cu eroare de sintaxă la slide-ul de predare.** Arhiva și mesajul conțin totuși un `camara.py` care se importă: funcția pleacă sub formă de schelet, iar încercarea studentului rămâne în comentariu. (Task 7)
3. **Diacritice și ghilimele.** Canal scris fără diacritice (`"Cautare"`) dă o eroare care enumeră canalele valide; cod cu trei ghilimele sau cu accente grave nu rupe mesajul pentru Pi; arhiva păstrează UTF-8. (Task 2, Task 10)
4. **Reîncărcarea paginii sau închiderea filei.** Studentul revine la același ecran, cu funcțiile scrise și exercițiile bifate. Dacă memoria browserului nu e disponibilă, lecția merge fără păstrare, nu crapă. (Task 4)
5. **Python nu se încarcă** (rețea slabă, browser vechi). Ecranele fără cod merg în continuare; cele cu cod arată un mesaj clar și un buton de reîncercare. (Task 6)

---

## Structura fișierelor

```
lectia-2/
  index.html                    ecranele lecției
  assets/stil.css
  assets/fonturi/               woff2, aceleași familii ca în Lecția 1
  assets/js/stare.js            starea studentului, păstrată în browser
  assets/js/nav.js              navigare între ecrane, progres, cuprins
  assets/js/verifica.js         verificatoare pure pentru exercițiile fără cod
  assets/js/exercitii.js        widgeturile, legate de DOM
  assets/js/python.js           interfața către Python din pagină
  assets/js/python.worker.js    Pyodide în Web Worker
  assets/js/camara.js           compune camara.py din funcțiile studentului
  assets/js/zip.js              scrie arhive ZIP fără compresie
  assets/js/mesaj.js            compune mesajul pentru Pi
  assets/js/predare.js          slide-ul de predare
  assets/python/                distribuția Pyodide, comisă în depozit
  date/camara_saptamanal.csv
  pachet/AGENTS.md  CITESTE.md  requirements.txt  _lectie.py
  pachet/camara_sablon.py       șablonul lui camara.py, cu marcaje
  pachet/teste/test_camara.py
  pachet/date/camara_saptamanal.csv
  pachet.zip
scripts/ia_pyodide.py           descarcă distribuția Pyodide fixată
scripts/impacheteaza.py         face pachet.zip din pachet/
teste-dev/lectia-2/
  requirements.txt              pandas, matplotlib, plotly, pytest, playwright, pytest-playwright
  solutii.py                    corpurile de referință ale celor patru funcții
  conftest.py                   server static local și ajutoare
  test_lectie.py  test_camara_referinta.py  test_pachet.py  test_browser.py
  js/*.test.mjs
```

Decizii de structură: mai multe module mici în loc de un singur fișier ca la Lecția 1, pentru că logica (Python în worker, arhivă, mesaj) trebuie testată separat. Distribuția Pyodide se comite în depozit, fiindcă publicarea nu are pas de build.

---

### Task 1: `_lectie.py`, jurnalul de apeluri și rulatorul de teste

**Files:**
- Create: `lectia-2/pachet/_lectie.py`
- Create: `teste-dev/lectia-2/requirements.txt`, `teste-dev/lectia-2/conftest.py`
- Test: `teste-dev/lectia-2/test_lectie.py`

**Interfaces:**
- Produces:
  - `unealta(f)`: decorator. La fiecare apel adaugă o linie JSON în `jurnal.jsonl` din folderul curent și reface `jurnal.html`. Păstrează `__name__` și `__doc__`.
  - Chei în linia de jurnal: `ora` (ISO, secunde), `functie`, `argumente` (listă de texte scurte), și fie `rezultat` (text, cel mult 120 de caractere), fie `eroare` (tipul și mesajul).
  - Un `DataFrame` apare în jurnal ca `DataFrame(48 rânduri)`, nu ca tabel.
  - `ruleaza_teste(functie: str, modul: str = "teste.test_camara") -> list[dict]`, fiecare element `{"nume", "descriere", "trecut", "mesaj"}`. Rulează funcțiile `test_<functie>__*` din modul, în ordinea din fișier. `descriere` este prima linie din docstring-ul testului.
  - Pe `sys.platform == "emscripten"` decoratorul nu scrie nimic pe disc.

- [ ] **Step 1: Scrie `teste-dev/lectia-2/requirements.txt` și creează mediul de dezvoltare**

Conținut: `pandas`, `matplotlib`, `plotly`, `pytest`, `playwright`, `pytest-playwright`. Run: `python3 -m venv .venv-dev && .venv-dev/bin/pip install -r teste-dev/lectia-2/requirements.txt && .venv-dev/bin/playwright install chromium`. Adaugă `.venv-dev/` în `.gitignore`.

- [ ] **Step 2: Scrie `conftest.py`**

Pune `lectia-2/pachet` pe `sys.path`. Fixture `folder_lucru(tmp_path, monkeypatch)`: copiază `pachet/` în `tmp_path`, face `chdir` acolo, întoarce calea.

- [ ] **Step 3: Scrie testele care pică**

```python
def test_apelul_ajunge_in_jurnal(folder_lucru):
    from _lectie import unealta
    @unealta
    def dublu(x):
        "Dublează."
        return x * 2
    assert dublu(21) == 42
    linie = json.loads((folder_lucru / "jurnal.jsonl").read_text("utf-8").splitlines()[-1])
    assert linie["functie"] == "dublu" and linie["argumente"] == ["21"] and linie["rezultat"] == "42"
    assert dublu.__doc__ == "Dublează."

def test_eroarea_ajunge_in_jurnal_si_se_propaga(folder_lucru):
    # funcție care ridică ValueError("nu"): pytest.raises, iar linia are "eroare" == "ValueError: nu" și nu are "rezultat"

def test_dataframe_apare_pe_scurt(folder_lucru):
    # argument DataFrame cu 48 de rânduri -> "DataFrame(48 rânduri)"

def test_rezultat_lung_este_scurtat(folder_lucru):
    # rezultat text de 500 de caractere -> len(linie["rezultat"]) <= 120

def test_jurnal_html_se_reface(folder_lucru):
    # după un apel: jurnal.html există, conține numele funcției,
    # conține 'http-equiv="refresh"', nu conține "http://" sau "https://"

def test_ruleaza_teste_intoarce_rezultate_pe_test(folder_lucru):
    # scrie un modul teste/test_proba.py cu test_f__trece (docstring "Merge.") și test_f__pica (assert 1 == 2, "nu e egal")
    # ruleaza_teste("f", "teste.test_proba") == [
    #   {"nume": "test_f__trece", "descriere": "Merge.", "trecut": True, "mesaj": ""},
    #   {"nume": "test_f__pica", "descriere": ..., "trecut": False, "mesaj": conține "nu e egal"}]
```

- [ ] **Step 4: Rulează și verifică eșecul**

Run: `.venv-dev/bin/pytest teste-dev/lectia-2/test_lectie.py -v`. Expected: FAIL, `ModuleNotFoundError: _lectie`.

- [ ] **Step 5: Implementează `_lectie.py`**

Doar biblioteca standard. `jurnal.html`: pagină autonomă, se reîmprospătează la 3 secunde, tabel cu cele mai noi apeluri sus, apoi listă de legături către fișierele din `grafice/` dacă folderul există. `ruleaza_teste` reimportă modulul de teste și `camara` la fiecare apel (`importlib.reload`), ca să vadă codul nou.

- [ ] **Step 6: Rulează și verifică**

Run: aceeași comandă. Expected: 6 passed.

- [ ] **Step 7: Commit**

```bash
git add lectia-2/pachet/_lectie.py teste-dev/lectia-2 .gitignore
git commit -m "Add call journal and test runner for lesson 2 package"
```

---

### Task 2: Șablonul `camara.py`, testele funcțiilor și soluțiile de referință

**Files:**
- Create: `lectia-2/pachet/camara_sablon.py`, `lectia-2/pachet/teste/__init__.py`, `lectia-2/pachet/teste/test_camara.py`
- Create: `lectia-2/pachet/date/camara_saptamanal.csv`, `lectia-2/date/camara_saptamanal.csv` (copii ale celui din `suport-curs/date/`)
- Create: `teste-dev/lectia-2/solutii.py`
- Test: `teste-dev/lectia-2/test_camara_referinta.py`

**Interfaces:**
- Consumes: `unealta`, `ruleaza_teste` din Task 1.
- Produces:
  - `camara_sablon.py`: fișier Python valid. Conține `COSTURI_FIXE_LUNA = 10_000`, `incarca(cale="date/camara_saptamanal.csv") -> DataFrame` (scrisă de noi, fără marcaj) și cele patru funcții cu `@unealta`. Corpul fiecărei funcții stă între liniile `    # >>> corp:<nume>` și `    # <<< corp:<nume>`; între ele, scheletul: `    raise NotImplementedError("<nume> nu este terminată")`. Docstring-ul stă între `    # >>> doc:<nume>` și `    # <<< doc:<nume>`.
  - Semnături:
    - `rezultat_lunar(df, luna) -> float`: suma `contributie` pe lună minus `COSTURI_FIXE_LUNA`, rotunjit la 2 zecimale.
    - `venit_pe_canal(df, luna) -> Series`: index `canal`, valori suma `venit`, ordonat descrescător.
    - `rata_conversie(df, canal, luna=None) -> float`: `comenzi.sum() / vizite.sum() * 100`, rotunjit la 2 zecimale. Canal necunoscut: `ValueError` al cărui mesaj conține toate cele patru canale valide.
    - `grafic_canale(df, luna, cale=None) -> Figure`: bare cu venitul pe canal, axa y de la 0, titlu care conține luna, eticheta y `Venit (lei)`. Salvează la `cale` dacă e dată.
  - `solutii.py`: dicționar `SOLUTII = {"rezultat_lunar": {"corp": "...", "doc": "..."}, ...}` și `compune(solutii: dict) -> str`, care întoarce textul lui `camara.py` cu marcajele înlocuite. Aceeași regulă de înlocuire o reface Task 7 în JavaScript.
  - Nume de teste, în `teste/test_camara.py`, funcții simple cu `assert`, fără fixture: `test_rezultat_lunar__septembrie`, `__noiembrie`, `__octombrie`; `test_venit_pe_canal__noiembrie_ordonat`, `__patru_canale`; `test_rata_conversie__email_septembrie`, `__reclame_noiembrie`, `__toate_lunile`, `__canal_necunoscut`; `test_grafic_canale__patru_bare`, `__axa_de_la_zero`, `__titlu_si_eticheta`, `__salveaza_fisier`.

- [ ] **Step 1: Scrie `test_camara.py` cu valorile din date**

```python
def test_rezultat_lunar__septembrie():
    "Septembrie dă 18.088 lei, ca în Lecția 1."
    assert camara.rezultat_lunar(DF, "septembrie") == 18088.0
# noiembrie 6758.05, octombrie 10203.09

def test_venit_pe_canal__noiembrie_ordonat():
    "Canalele din noiembrie, de la cel mai mare venit la cel mai mic."
    s = camara.venit_pe_canal(DF, "noiembrie")
    assert list(s.index) == ["Căutare", "Reclame", "Email", "Direct"]
    assert list(s.values) == [37350, 30030, 21285, 20460]

def test_rata_conversie__email_septembrie():      # 5.04
def test_rata_conversie__reclame_noiembrie():     # 1.8
def test_rata_conversie__toate_lunile():
    "Fără lună: rata pe tot intervalul, nu media ratelor săptămânale."
    assert camara.rata_conversie(DF, "Reclame") == 1.82
    assert camara.rata_conversie(DF, "Căutare") == 2.51
def test_rata_conversie__canal_necunoscut():
    "Un canal scris greșit dă o eroare care arată canalele valide."
    # "Cautare" (fără diacritice) -> ValueError; mesajul conține "Căutare", "Direct", "Email", "Reclame"

def test_grafic_canale__patru_bare():             # len(fig.axes[0].patches) == 4, înălțimile == venitul din noiembrie
def test_grafic_canale__axa_de_la_zero():         # fig.axes[0].get_ylim()[0] == 0
def test_grafic_canale__titlu_si_eticheta():      # "noiembrie" în titlu; ylabel == "Venit (lei)"
def test_grafic_canale__salveaza_fisier():        # cale în tempfile -> fișierul există și nu e gol
```

`DF = camara.incarca()` la nivel de modul. Testele de grafic fixează backendul `Agg` și închid figura.

- [ ] **Step 2: Scrie `test_camara_referinta.py`**

```python
def test_sablonul_se_importa_si_toate_testele_pica(folder_lucru):
    # copiază camara_sablon.py ca camara.py; pentru fiecare din cele 4 funcții,
    # toate rezultatele ruleaza_teste(f) au trecut == False și mesajul conține "nu este terminată"

def test_solutiile_trec_toate_testele(folder_lucru):
    # scrie compune(SOLUTII) ca camara.py; toate cele 13 teste au trecut == True

def test_media_ratelor_este_prinsa(folder_lucru):
    # corp greșit pentru rata_conversie: media coloanei comenzi/vizite pe rânduri
    # test_rata_conversie__toate_lunile pică; mesajul nu e gol

def test_fisierele_de_date_sunt_identice():
    # cele două copii din lectia-2 sunt identice octet cu octet cu suport-curs/date/camara_saptamanal.csv
```

- [ ] **Step 3: Rulează și verifică eșecul**

Run: `.venv-dev/bin/pytest teste-dev/lectia-2/test_camara_referinta.py -v`. Expected: FAIL, lipsesc `camara_sablon.py` și `solutii.py`.

- [ ] **Step 4: Scrie `camara_sablon.py`, copiază datele, scrie `solutii.py`**

Soluțiile folosesc doar operații din capitolul 8 al suportului: filtrare cu mască, `groupby`, `sum`, `sort_values`, `round`, `plt.subplots`, `ax.bar`.

- [ ] **Step 5: Rulează și verifică**

Run: `.venv-dev/bin/pytest teste-dev/lectia-2 -v`. Expected: toate trec.

- [ ] **Step 6: Commit**

```bash
git add lectia-2/pachet lectia-2/date teste-dev/lectia-2
git commit -m "Add camara template, function tests and reference solutions"
```

---

### Task 3: Restul pachetului și `pachet.zip`

**Files:**
- Create: `lectia-2/pachet/AGENTS.md`, `lectia-2/pachet/CITESTE.md`, `lectia-2/pachet/requirements.txt`
- Create: `scripts/impacheteaza.py`, `lectia-2/pachet.zip`
- Modify: `.gitignore` (excepție pentru `lectia-2/pachet.zip`)
- Test: `teste-dev/lectia-2/test_pachet.py`

**Interfaces:**
- Produces:
  - `python3 scripts/impacheteaza.py` scrie `lectia-2/pachet.zip` din `lectia-2/pachet/`, cu căi relative la `pachet/`, în ordine alfabetică, cu dată fixă în intrări, ca două rulări să dea același fișier. Exclude `__pycache__`.
  - `requirements.txt`: `pandas>=2.2`, `matplotlib>=3.8`, `plotly>=5.20`, `pytest>=8`.

- [ ] **Step 1: Scrie testele care pică**

```python
def test_arhiva_contine_exact_pachetul():
    # rulează impacheteaza.py; numele din zip == fișierele din pachet/ fără __pycache__
def test_arhiva_este_reproductibila():
    # două rulări -> aceiași octeți
def test_agents_md_are_regulile():
    # conține, fiecare: "camara.py", "grafice/", "_lectie.py", "teste/test_camara.py", "teste/test_student.py", "docstring", "română"
def test_fara_liniuta_de_dialog_si_fara_adrese_externe():
    # niciun fișier text din lectia-2/pachet nu conține U+2014 sau U+2013
def test_pachetul_merge_cap_coada(tmp_path):
    # dezarhivează pachet.zip, scrie compune(SOLUTII) ca camara.py,
    # rulează "python -m pytest teste -q" în subproces -> cod de ieșire 0, iar jurnal.jsonl există
```

- [ ] **Step 2: Rulează și verifică eșecul**

Run: `.venv-dev/bin/pytest teste-dev/lectia-2/test_pachet.py -v`. Expected: FAIL.

- [ ] **Step 3: Scrie `AGENTS.md`**

Regulile, câte una pe rând, scurte, la imperativ: folosește funcțiile din `camara.py` și nu reface aceleași calcule altfel; rulează Python din `.venv`; salvează graficele în `grafice/` (PNG pentru matplotlib, HTML cu biblioteca inclusă pentru plotly, `include_plotlyjs=True`); pune `@unealta` și un docstring pe orice funcție nouă; nu modifica `_lectie.py`, `teste/test_camara.py` și `date/`; testele noi merg în `teste/test_student.py`; răspunde în română. La început, două rânduri despre ce este folderul și ce înseamnă coloanele din CSV.

- [ ] **Step 4: Scrie `CITESTE.md`, `requirements.txt`, `impacheteaza.py`, excepția din `.gitignore`**

`CITESTE.md`: pașii pentru student, pe macOS și pe Windows (creare `.venv`, instalare, `pi`), cel mult o pagină.

- [ ] **Step 5: Rulează și verifică**

Run: `python3 scripts/impacheteaza.py && .venv-dev/bin/pytest teste-dev/lectia-2 -v`. Expected: toate trec.

- [ ] **Step 6: Commit**

```bash
git add lectia-2/pachet lectia-2/pachet.zip scripts/impacheteaza.py teste-dev/lectia-2/test_pachet.py .gitignore
git commit -m "Add Pi rules, student readme and reproducible package archive"
```

---

### Task 4: Scheletul paginii: ecrane, navigare, stare, fonturi locale

**Files:**
- Create: `lectia-2/index.html`, `lectia-2/assets/stil.css`, `lectia-2/assets/fonturi/*`, `lectia-2/assets/js/stare.js`, `lectia-2/assets/js/nav.js`
- Test: `teste-dev/lectia-2/js/stare.test.mjs`, `teste-dev/lectia-2/test_browser.py`
- Modify: `teste-dev/lectia-2/conftest.py` (fixture `site`)

**Interfaces:**
- Produces:
  - Ecran: `<section class="screen" data-id="..." data-act="0..7" data-title="...">`, ca în Lecția 1 (acolo `data-stage`). Citește `lectia-1-interactiva/lectia-1-ebusiness.html` pentru stil, bara de progres, cuprins și notele profesorului, și păstrează aceleași convenții vizuale.
  - `stare.js`: `creeazaStare(depozit = globalThis.localStorage)` întoarce `{ ia(cheie, implicit), pune(cheie, valoare), sterge(), laSchimbare(cb) }`. Cheia din depozit: `lectia2.v1`. Chei folosite de alte taskuri: `ecran` (text, `data-id`), `rezolvate` (obiect `id -> true`), `functii` (obiect `nume -> {corp, doc, trecut}`).
  - `nav.js`: `mergiLa(id)`, `inainte()`, `inapoi()`; tastele săgeți; la încărcare deschide ecranul din stare.
  - Fixture `site`: pornește `python -m http.server` pe un port liber, cu rădăcina în `lectia-2/`, și întoarce adresa.

- [ ] **Step 1: Scrie testele pentru `stare.js`**

```js
test("pune apoi ia intoarce valoarea, si dupa recreare din acelasi depozit", ...)
test("depozit cu JSON stricat sub cheie: porneste gol, nu arunca", ...)
test("depozit care arunca la setItem: pune merge in memorie, nu arunca", ...)
test("depozit undefined: merge in memorie", ...)
test("laSchimbare este chemat cu cheia schimbata", ...)
```

Run: `node --test teste-dev/lectia-2/js/`. Expected: FAIL, modul lipsă.

- [ ] **Step 2: Implementează `stare.js`**, apoi rulează din nou. Expected: 5 pass.

- [ ] **Step 3: Scrie proba în browser**

```python
def test_nicio_cerere_in_afara_site_ului(page, site):
    cereri = []
    page.on("request", lambda r: cereri.append(r.url))
    page.goto(site); page.wait_for_load_state("networkidle")
    assert all(u.startswith(site) or u.startswith("data:") or u.startswith("blob:") for u in cereri)

def test_revine_la_acelasi_ecran_dupa_reincarcare(page, site):
    # apasă "înainte" de două ori, reîncarcă, ecranul vizibil are același data-id

def test_fara_liniuta_de_dialog_in_pagina():
    # index.html și fișierele din assets/js și stil.css nu conțin U+2014 sau U+2013
```

Run: `.venv-dev/bin/pytest teste-dev/lectia-2/test_browser.py -v`. Expected: FAIL.

- [ ] **Step 4: Adu fonturile local**

Citește familiile din linia cu `fonts.googleapis.com` din Lecția 1, descarcă fișierele `woff2` pentru subseturile latin și latin-ext în `assets/fonturi/`, declară-le cu `@font-face` în `stil.css`. Pune alături fișierele de licență ale fonturilor.

- [ ] **Step 5: Scrie `index.html`, `stil.css`, `nav.js`**

Deocamdată cu trei ecrane de probă. Scripturile se încarcă cu `<script type="module">`.

- [ ] **Step 6: Rulează și verifică**

Run: `node --test teste-dev/lectia-2/js/ && .venv-dev/bin/pytest teste-dev/lectia-2/test_browser.py -v`. Expected: toate trec.

- [ ] **Step 7: Commit**

```bash
git add lectia-2/index.html lectia-2/assets teste-dev/lectia-2
git commit -m "Add lesson 2 page shell with navigation, saved state and local fonts"
```

---

### Task 5: Exercițiile fără cod

**Files:**
- Create: `lectia-2/assets/js/verifica.js`, `lectia-2/assets/js/exercitii.js`
- Modify: `lectia-2/assets/stil.css`
- Test: `teste-dev/lectia-2/js/verifica.test.mjs`, `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: `creeazaStare` (Task 4).
- Produces:
  - Un exercițiu în pagină: `<div class="ex" data-tip="..." data-id="...">` cu un `<script type="application/json">` înăuntru, care îi dă configurația. `exercitii.js` exportă `inregistreaza(tip, monteaza)` și `monteazaTot(radacina, {stare, python})`. Când un exercițiu e rezolvat, scrie `rezolvate[id] = true` și emite evenimentul `ex:rezolvat` pe element.
  - Tipuri și verificatoare pure, toate întorc `{corect: boolean, detalii}`:

| `data-tip` | Gest | Verificator în `verifica.js` |
|---|---|---|
| `alegere` | alege o variantă; cu `"predictie": true` arată rezultatul abia după alegere | `verificaAlegere(config, indice)` |
| `cosuri` | trage cartonașe în categorii | `verificaCosuri(config, asezare)`, `detalii` = cartonașele greșite |
| `ordine` | aranjează linii | `verificaOrdine(config, ordine)`; acceptă orice ordine din `config.acceptate` |
| `potrivire` | unește două coloane | `verificaPotrivire(config, perechi)` |
| `click` | apasă pe elementul cerut (celulă, coloană, linie de cod, element de listă) | `verificaClick(config, tinta)` |
| `gol` | pune o piesă într-un gol dintr-o linie de cod | `verificaGol(config, valori)`; compară după eliminarea spațiilor și tratează `'` și `"` la fel |
| `glisor` | mișcă valori, vede codul și rezultatul schimbându-se | fără verificare; `calculeazaGlisor(config, valori)` întoarce textul codului și rezultatul |
| `pas` | apasă „următorul”, vede variabilele la fiecare linie | fără verificare; urma de execuție vine din configurație |
| `copiere` | copiază un text, apoi bifează singur „am făcut” | fără verificare |

  - Toate gesturile de tras au și variantă prin click (alege piesa, apoi ținta), pentru ecrane tactile și tastatură.

- [ ] **Step 1: Scrie testele pentru verificatoare**

Câte un test pentru răspuns corect și unul pentru greșit la fiecare verificator, plus:

```js
test("verificaGol: spatii si tipul ghilimelelor nu conteaza", () => {
  const c = { goluri: [{ acceptate: ['"Reclame"'] }] };
  assert.equal(verificaGol(c, ["'Reclame'"]).corect, true);
  assert.equal(verificaGol(c, [' "Reclame" ']).corect, true);
  assert.equal(verificaGol(c, ['"reclame"']).corect, false);
});
test("verificaCosuri: detalii enumera doar cartonasele gresite", ...)
test("verificaOrdine: accepta a doua ordine valida din config.acceptate", ...)
test("calculeazaGlisor: pret 150 si comenzi 60 dau venit 9000", ...)
```

Run: `node --test teste-dev/lectia-2/js/`. Expected: FAIL.

- [ ] **Step 2: Implementează `verifica.js`**, rulează. Expected: pass.

- [ ] **Step 3: Scrie proba în browser**

Pe o pagină de probă `teste-dev/lectia-2/pagini/exercitii.html`, servită de un al doilea fixture, cu câte un exercițiu din fiecare tip:

```python
def test_cosuri_prin_click_se_rezolva_si_ramane_bifat_dupa_reincarcare(page, pagina_exercitii): ...
def test_alegere_predictie_ascunde_rezultatul_pana_la_alegere(page, pagina_exercitii): ...
def test_glisor_schimba_codul_si_rezultatul(page, pagina_exercitii): ...
```

- [ ] **Step 4: Implementează `exercitii.js` și stilurile**, rulează toate testele. Expected: pass.

- [ ] **Step 5: Commit**

```bash
git add lectia-2/assets teste-dev/lectia-2
git commit -m "Add no-code exercise widgets with pure checkers"
```

---

### Task 6: Python în pagină

**Files:**
- Create: `scripts/ia_pyodide.py`, `lectia-2/assets/python/*`
- Create: `lectia-2/assets/js/python.js`, `lectia-2/assets/js/python.worker.js`
- Modify: `lectia-2/assets/js/exercitii.js` (tipurile `cod` și `constructor`)
- Test: `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: `_lectie.py`, `teste/test_camara.py`, datele (Task 1, Task 2), servite din `pachet/` și `date/`.
- Produces, din `python.js`:
  - `creeazaPython({radacina = "assets/python/", timpMs = 10000})` întoarce:
  - `porneste(): Promise<void>`. Încarcă Pyodide în worker, apoi `pandas` și `matplotlib`, scrie în sistemul de fișiere al workerului `date/camara_saptamanal.csv`, `_lectie.py`, `teste/__init__.py`, `teste/test_camara.py`. Fixează backendul `Agg`. Se poate chema de mai multe ori.
  - `stare(): "neincarcat" | "incarca" | "gata" | "eroare"` și `laSchimbare(cb)`.
  - `ruleaza(cod): Promise<{ok, stdout, valoare, eroare, imagini}>`. `valoare` este reprezentarea ultimei expresii sau `null`. `eroare` este ultima linie din traceback, plus numărul liniei din codul studentului. `imagini` sunt figurile matplotlib deschise, ca adrese `data:image/png`, închise după citire.
  - `testeaza(camaraPy, functie): Promise<{ok, teste}>`. Scrie `camara.py`, cheamă `_lectie.ruleaza_teste(functie)`. `ok` este adevărat doar dacă toate au trecut. O eroare de sintaxă în `camaraPy` dă `ok: false` și un singur element în `teste` cu mesajul erorii.
  - La depășirea `timpMs`: workerul este oprit, promisiunea se rezolvă cu `ok: false` și `eroare: "Codul a rulat prea mult și a fost oprit. Verifică buclele."`, iar următorul apel repornește singur workerul.
  - Tipuri noi de exercițiu: `cod` (editor mic, buton „Rulează”, verificare prin `config.asteptat`, comparat cu `valoare` sau cu `stdout`) și `constructor` (trei liste: grupează după, coloană, operație; generează o linie pandas, o rulează și arată tabelul).

- [ ] **Step 1: Scrie `scripts/ia_pyodide.py` și adu distribuția**

Constantă `PYODIDE_VERSIUNE`, fixată la ultima versiune stabilă publicată la momentul implementării (cu Python 3.11 sau mai nou). Descarcă arhiva versiunii din pagina de lansări a proiectului Pyodide și copiază în `lectia-2/assets/python/` doar fișierele de bază cerute de `loadPyodide` în acea versiune (modulul de încărcare, fișierul `.wasm`, biblioteca standard, `pyodide-lock.json`) și fișierele pachetelor `pandas`, `matplotlib` cu toate dependențele lor din `pyodide-lock.json`. Scrie `assets/python/VERSIUNE.txt`. Verifică sumele din fișierul de blocare. Notează în commit dimensiunea totală.

- [ ] **Step 2: Scrie probele în browser**

```python
def test_python_calculeaza_rezultatul_din_lectia_1(page, pagina_python):
    # ruleaza: import pandas as pd; df = pd.read_csv("date/camara_saptamanal.csv");
    #          round(df[df.luna == "septembrie"].contributie.sum() - 10000, 2)
    # -> ok True, valoare "18088.0"

def test_bucla_infinita_este_oprita_si_urmatoarea_rulare_merge(page, pagina_python):
    # creeazaPython({timpMs: 3000}); ruleaza("while True: pass") -> ok False, eroare conține "prea mult"
    # apoi ruleaza("1 + 1") -> ok True, valoare "2"

def test_eroarea_arata_linia_studentului(page, pagina_python):
    # ruleaza("x = 1\ny = x + nedefinit") -> ok False, eroare conține "NameError" și "linia 2"

def test_grafic_matplotlib_iese_ca_imagine(page, pagina_python):
    # cod cu plt.bar(...) -> imagini are un element care începe cu "data:image/png"

def test_testeaza_cu_solutiile_trece_si_cu_sablonul_pica(page, pagina_python): ...
def test_sintaxa_stricata_nu_arunca(page, pagina_python):
    # testeaza("def f(:\n", "rezultat_lunar") -> ok False, un element, mesaj conține "SyntaxError"

def test_incarcarea_esuata_arata_mesaj_si_reincercare(page, site):
    # page.route("**/pyodide.asm.wasm", abort); un ecran cu exercițiu "cod" arată mesajul de eroare
    # și butonul "Încearcă din nou"; un ecran cu exercițiu "alegere" merge normal

def test_python_nu_cere_nimic_din_afara_site_ului(page, pagina_python):
    # ca în Task 4, după porneste()
```

`pagina_python` este o pagină de probă în `teste-dev/lectia-2/pagini/`, care expune `window.py`.

- [ ] **Step 3: Rulează și verifică eșecul.** Run: `.venv-dev/bin/pytest teste-dev/lectia-2/test_browser.py -v -k python`. Expected: FAIL.

- [ ] **Step 4: Implementează `python.worker.js` și `python.js`**

Workerul este de tip modul și importă `pyodide.mjs` din `radacina`. Protocol: mesaje `{id, tip, ...}` și răspunsuri `{id, ...}`. Oprirea la timp se face cu `worker.terminate()` din firul principal, nu din interior.

- [ ] **Step 5: Adaugă tipurile `cod` și `constructor` în `exercitii.js`**

Când `python.stare()` nu este `gata`, exercițiul arată starea (se încarcă, eroare cu buton de reîncercare) în locul butonului „Rulează”.

- [ ] **Step 6: Pornește încărcarea din timp**

`nav.js` cheamă `python.porneste()` în fundal la intrarea pe primul ecran al actului 1, fără să blocheze navigarea. Un indicator discret în bara de sus arată starea.

- [ ] **Step 7: Rulează toate testele.** Expected: pass.

- [ ] **Step 8: Commit**

```bash
git add scripts/ia_pyodide.py lectia-2/assets teste-dev/lectia-2
git commit -m "Run Python in the page through a Pyodide worker with timeout"
```

---

### Task 7: Editorul de funcții și compunerea lui `camara.py`

**Files:**
- Create: `lectia-2/assets/js/camara.js`
- Modify: `lectia-2/assets/js/exercitii.js` (tipul `functie`)
- Test: `teste-dev/lectia-2/js/camara.test.mjs`, `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: marcajele din `camara_sablon.py` (Task 2); `testeaza` (Task 6); cheia de stare `functii` (Task 4).
- Produces:
  - `compuneCamara(sablon: string, functii: {[nume]: {corp, doc, trecut}}, {doarTrecute = false} = {}) -> string`. Pentru fiecare funcție înlocuiește conținutul dintre marcajele `corp` și `doc`. Corpul studentului este indentat cu patru spații pe fiecare linie. Funcție absentă: rămâne scheletul. Cu `doarTrecute: true`, o funcție cu `trecut !== true` primește scheletul, urmat de încercarea studentului, fiecare linie prefixată cu `    # `, sub rândul `    # Încercarea ta, neterminată:`.
  - `NUME_FUNCTII = ["rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"]`.
  - Tipul de exercițiu `functie`: semnătura și docstring-ul afișate fix, zonă de scris pentru corp, buton „Rulează testele”, lista testelor cu `descriere` și starea fiecăruia, mesajul primului test picat, indicii în trei trepte din `config.indicii`, buton „Readu scheletul”. Pentru `grafic_canale` arată și imaginea. Salvează în stare la fiecare rulare.

- [ ] **Step 1: Scrie testele pentru `compuneCamara`**

```js
test("fara functii: rezultatul este sablonul neschimbat", ...)
test("corpul studentului este indentat si pus intre marcaje", ...)
test("taburi si linii goale in corp: indentare cu spatii, liniile goale raman goale", ...)
test("doarTrecute: functia netrecuta primeste scheletul si incercarea in comentariu", () => {
  const out = compuneCamara(SABLON, { rata_conversie: { corp: "return 1 +", trecut: false } }, { doarTrecute: true });
  assert.match(out, /raise NotImplementedError\("rata_conversie nu este terminată"\)/);
  assert.match(out, /# Încercarea ta, neterminată:\n    # return 1 \+/);
});
test("docstring cu trei ghilimele in text nu rupe fisierul", ...)   // sunt înlocuite cu trei apostrofuri
test("rezultatul pentru solutiile de referinta este identic cu compune() din Python", ...)
```

Ultimul test citește un fișier generat de `teste-dev/lectia-2/solutii.py` rulat ca script (`python solutii.py > /tmp/...`) sau comis ca `teste-dev/lectia-2/js/camara_referinta.py.txt`; alege varianta comisă și adaugă în `test_camara_referinta.py` un test care verifică că fișierul este la zi.

Run: `node --test teste-dev/lectia-2/js/`. Expected: FAIL.

- [ ] **Step 2: Implementează `camara.js`**, rulează. Expected: pass.

- [ ] **Step 3: Scrie probele în browser**

```python
def test_functia_cu_sintaxa_stricata_compusa_cu_doarTrecute_se_importa(page, pagina_python):
    # compuneCamara cu rata_conversie = "return 1 +" netrecută și doarTrecute -> testeaza(..., "rezultat_lunar")
    # nu întoarce SyntaxError

def test_editorul_bifeaza_testele_si_pastreaza_codul(page, pagina_exercitii):
    # scrie corpul de referință pentru rezultat_lunar, apasă "Rulează testele":
    # trei teste verzi; după reîncărcare, corpul este în zona de scris

def test_indiciile_apar_pe_rand(page, pagina_exercitii): ...
```

- [ ] **Step 4: Implementează tipul `functie`**, rulează. Expected: pass.

- [ ] **Step 5: Commit**

```bash
git add lectia-2/assets teste-dev/lectia-2
git commit -m "Add function editor with tests, hints and camara.py composer"
```

---

### Task 8: Ecranele deschiderii și ale actelor 1, 2, 3

**Files:**
- Modify: `lectia-2/index.html`
- Test: `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: tipurile de exercițiu din Task 5 și Task 6.
- Produces: ecranele de mai jos, cu aceste `data-id`. Textul ecranelor îl scrie implementatorul, în tonul Lecției 1; valorile vin din date.

| `data-id` | Tip | Conținut |
|---|---|---|
| `d-rol` | fără | Unde am rămas după Lecția 1: comenzile cresc, rezultatul scade de la 18.088 la 6.758 lei. Azi refacem calculul în cod. |
| `d-predictie` | `alegere`, predicție | Trei rânduri de cod care calculează rezultatul din septembrie. „Ce va afișa?” |
| `a1-glisor` | `glisor` | `pret`, `comenzi`, `venit = pret * comenzi`. Valori de pornire 150 și 60, venit 9000 (săptămâna 1, Căutare). |
| `a1-cosuri` | `cosuri` | Valori din tabel în `text`, `număr întreg`, `număr cu zecimale`, `adevărat/fals`: `"Email"`, `553`, `4050.0`, `True`, `"noiembrie"`, `2380`. |
| `a1-lista` | `click` | `canale = ["Căutare", "Reclame", "Email", "Direct"]`. „Apasă pe `canale[2]`.” Numărătoarea începe de la zero. |
| `a1-dictionar` | `click` | Dicționar cu vizite, comenzi, venit pentru septembrie (18860, 553, 85400). „Apasă pe `luna["comenzi"]`.” |
| `a2-predictie` | `alegere`, predicție | `if contributie < 0:` pentru săptămâna 5 Reclame (-751.8) și săptămâna 1 Reclame. |
| `a2-pas` | `pas` | `for` peste cele patru săptămâni din octombrie ale canalului Reclame, adunând contribuția. |
| `a2-gol` | `gol`, apoi rulare | `if contributie ___ 0:` într-o buclă care numără săptămânile pe pierdere. Rezultat: 8, toate la Reclame. |
| `a3-coloana` | `click` | Primele rânduri din tabel. „Apasă pe coloana care spune cât rămâne după costuri.” |
| `a3-celula` | `click` | „Găsește cea mai slabă săptămână.” Săptămâna 9, Reclame, -2938.6. |
| `a3-selectie` | `constructor` simplu | Alege canal și lună; apar rândurile și linia de cod care le-a produs. |
| `a3-gol-filtru` | `gol`, apoi rulare | `df[df["canal"] == ___]`, piese: `"Reclame"`, `Reclame`, `"reclame"`. |
| `a3-gol-coloana` | `gol`, apoi rulare | `df["rata"] = df["comenzi"] / df[___] * 100`. |
| `a3-constructor` | `constructor` | Grupează după `luna`, coloana `contributie`, operația `sum`: 28088, 20203.09, 16758.05. Apoi scade costurile fixe și regăsește cifrele din Lecția 1. |

- [ ] **Step 1: Scrie proba**

```python
ECRANE_1 = ["d-rol", "d-predictie", "a1-glisor", ..., "a3-constructor"]   # toate cele 15, în ordine

def test_ecranele_exista_in_ordine(page, site):
    # lista de data-id din pagină începe cu ECRANE_1

def test_actele_1_3_se_pot_parcurge_cu_raspunsurile_corecte(page, site):
    # pentru fiecare ecran cu verificare, dă răspunsul corect prin interfață și așteaptă "ex:rezolvat";
    # la a2-gol rezultatul afișat este 8; la a3-constructor apar 18088.0 și 6758.05
```

- [ ] **Step 2: Rulează și verifică eșecul.** Expected: FAIL.

- [ ] **Step 3: Scrie ecranele** în `index.html`, înlocuind ecranele de probă din Task 4.

- [ ] **Step 4: Rulează toate testele.** Expected: pass.

- [ ] **Step 5: Commit**

```bash
git add lectia-2/index.html teste-dev/lectia-2
git commit -m "Add lesson 2 opening and acts 1 to 3"
```

---

### Task 9: Ecranele actelor 4 și 5

**Files:**
- Modify: `lectia-2/index.html`
- Test: `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: tipurile din Task 5, Task 6, Task 7; `SOLUTII` (Task 2) pentru probă.
- Produces:

| `data-id` | Tip | Conținut |
|---|---|---|
| `a4-anatomie` | `click` | O funcție completă. „Apasă pe nume, pe parametru, pe ce întoarce.” |
| `a4-ordine` | `ordine` | Liniile lui `rezultat_lunar`, amestecate. |
| `a4-greseala` | `click` | Un filtru cu `=` în loc de `==`, din capitolul 8.15. „Apasă pe linia greșită.” |
| `a4-f1` | `functie` | `rezultat_lunar`. Filtrul este dat, studentul scrie suma și scăderea. |
| `a4-f2` | `functie` | `venit_pe_canal`. Studentul scrie gruparea și sortarea. |
| `a4-f3` | `functie` | `rata_conversie`. Indiciul 2 numește capcana: rata din totaluri, nu media ratelor. |
| `a4-docstring` | `alegere`, apoi text | Trei descrieri pentru `rata_conversie`; alege-o pe cea după care un coleg ar ști când s-o folosească. Apoi studentul își scrie docstring-urile celor trei funcții. Se salvează în `functii[nume].doc`. |
| `a5-potrivire` | `potrivire` | Întrebări cu tipuri de grafic: comparație între canale cu bare, evoluție în timp cu linie, legătură buget și comenzi cu dispersie. |
| `a5-gol-bare` | `gol`, apoi rulare | `ax.bar(___, ___)` cu piesele `venit.index`, `venit.values`, `df`. Apare graficul. |
| `a5-axa` | `gol`, apoi rulare | Graficul cu axa trunchiată din Lecția 1; `ax.set_ylim(___)` cu piesele `0`, `20000`, `35000`. |
| `a5-f4` | `functie` | `grafic_canale`, cu imaginea afișată. |

- [ ] **Step 1: Scrie proba**

```python
def test_actele_4_5_se_pot_parcurge(page, site):
    # parcurge ecranele; în editoare scrie corpurile din SOLUTII;
    # după a5-f4, starea are trecut == True pentru toate cele patru funcții

def test_capcana_mediei_arata_mesajul_testului(page, site):
    # în a4-f3 scrie media ratelor pe rânduri: testul "toate lunile" este roșu și mesajul lui este vizibil
```

- [ ] **Step 2: Rulează și verifică eșecul.** Expected: FAIL.
- [ ] **Step 3: Scrie ecranele și configurațiile, cu câte trei indicii pe funcție.**
- [ ] **Step 4: Rulează toate testele.** Expected: pass.
- [ ] **Step 5: Commit**

```bash
git add lectia-2/index.html teste-dev/lectia-2
git commit -m "Add lesson 2 acts 4 and 5: functions and charts"
```

---

### Task 10: Slide-ul de predare: arhiva și mesajul pentru Pi

**Files:**
- Create: `lectia-2/assets/js/zip.js`, `lectia-2/assets/js/mesaj.js`, `lectia-2/assets/js/predare.js`
- Modify: `lectia-2/index.html` (ecranele `p-predare`, `p-pornire`)
- Test: `teste-dev/lectia-2/js/zip.test.mjs`, `teste-dev/lectia-2/js/mesaj.test.mjs`, `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: `compuneCamara`, `NUME_FUNCTII` (Task 7); `pachet.zip` și fișierele din `pachet/` (Task 3).
- Produces:
  - `creeazaZip(fisiere: {nume: string, continut: string | Uint8Array}[]) -> Uint8Array`. Fără compresie, nume și conținut UTF-8, cu indicatorul de nume UTF-8 pus.
  - `compuneMesaj({urlPachet, camaraPy, neterminate}) -> string`.
  - `predare.js`: citește lista fișierelor din `pachet/` dintr-un `pachet/continut.json` (scris de `impacheteaza.py`; adaugă-l acolo și în testul din Task 3), le aduce cu `fetch`, adaugă `camara.py` compus cu `doarTrecute: true` și oferă descărcarea ca `camara-lectia-2.zip`, cu toate fișierele sub folderul `camara-lectia-2/`. `camara_sablon.py` nu intră în arhiva studentului.
  - `urlPachet` este `new URL("pachet.zip", location.href).href`.

- [ ] **Step 1: Scrie testele pentru `zip.js`**

```js
test("arhiva este citita corect de zipfile din Python", () => {
  // scrie arhiva într-un fișier temporar, rulează python3 -c cu zipfile:
  // testzip() este None; numele și conținutul sunt cele date, inclusiv "date/căutare.txt" cu text "Căutare ăîâșț"
});
test("fisier gol si fisier binar", ...)
```

- [ ] **Step 2: Scrie testele pentru `mesaj.js`**

```js
test("mesajul contine adresa pachetului si camara.py intreg", ...)
test("mesajul cere cei patru pasi in ordine", () => {
  // pozițiile textelor "descarcă", "camara.py", "requirements.txt", "testele" sunt crescătoare
});
test("mesajul cere ca functiile sa ramana neschimbate", ...)
test("gardul de cod este mai lung decat orice sir de accente grave din cod", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: 'x = "```"\ny = "````"', neterminate: [] });
  assert.ok(m.includes("\n`````python\n"));
});
test("functiile neterminate sunt numite in mesaj", ...)
test("fara liniuta de dialog", ...)
```

Run: `node --test teste-dev/lectia-2/js/`. Expected: FAIL.

- [ ] **Step 3: Implementează `zip.js` și `mesaj.js`**, rulează. Expected: pass.

Textul mesajului, în română, la persoana a doua, cere lui Pi: (1) descarcă `urlPachet` și dezarhivează într-un folder nou `camara-lectia-2`; (2) scrie `camara.py` exact cu conținutul din mesaj, fără nicio schimbare; (3) creează `.venv` și instalează `requirements.txt`; (4) șterge `camara_sablon.py`, rulează testele și spune ce a trecut și ce nu, fără să repare nimic. La final: citește `AGENTS.md` și așteaptă întrebări.

- [ ] **Step 4: Scrie probele în browser**

```python
def test_arhiva_descarcata_trece_testele_local(page, site, tmp_path):
    # pune în stare soluțiile de referință ca trecute; pe p-predare apasă "Descarcă arhiva mea";
    # dezarhivează; "python -m pytest teste -q" în folder -> cod 0; AGENTS.md există; camara_sablon.py nu

def test_arhiva_cu_o_functie_neterminata_se_importa(page, site, tmp_path):
    # rata_conversie cu sintaxă stricată și trecut False -> "python -c 'import camara'" merge;
    # slide-ul arată trei bife și un semn de neterminat

def test_mesajul_copiat_contine_functiile_studentului(page, site):
    # dă permisiune de clipboard; apasă "Copiază mesajul pentru Pi"; textul din clipboard conține
    # adresa pachet.zip a site-ului și corpul scris de student
```

- [ ] **Step 5: Implementează `predare.js` și cele două ecrane**

`p-predare`: schița din secțiunea 5 a specificației. `p-pornire`: pașii pentru terminal, pe macOS și Windows, de tip `copiere`, pentru drumul cu arhiva (dezarhivează, deschide terminalul în folder, creează `.venv`, instalează, `pi`). Butonul de descărcare apare și în meniul paginii, de la actul 4 încolo.

- [ ] **Step 6: Rulează toate testele.** Expected: pass.

- [ ] **Step 7: Commit**

```bash
git add lectia-2 scripts/impacheteaza.py teste-dev/lectia-2
git commit -m "Add handoff slide: student archive and message for Pi"
```

---

### Task 11: Actul 6, încheierea și notele pentru profesor

**Files:**
- Modify: `lectia-2/index.html`
- Test: `teste-dev/lectia-2/test_browser.py`

**Interfaces:**
- Consumes: tipurile `alegere`, `copiere` (Task 5).
- Produces:

| `data-id` | Tip | Conținut |
|---|---|---|
| `m-ghiceste` | `alegere`, predicție | „Îl întrebi pe Pi de ce a scăzut rezultatul în noiembrie. Ce funcție cheamă întâi?” Apoi: deschide `jurnal.html` din folder și compară. |
| `m-intreaba` | `copiere` | Misiunea 1. Text de copiat: întrebarea despre noiembrie. La ce să te uiți: folosește funcțiile tale? Apar în jurnal? |
| `m-saboteaza` | `copiere` | Misiunea 2. Text de copiat: cere lui Pi să schimbe `rata_conversie` ca să întoarcă media ratelor săptămânale, apoi aceeași întrebare. Apoi text pentru reparare. |
| `m-deleaga` | `copiere` | Misiunea 3. Cere funcția `cost_pe_comanda(df, canal, luna)`. Studentul calculează de mână valoarea pentru Reclame în noiembrie (16800 / 286 = 58.74 lei) și cere un test cu ea. |
| `m-construieste` | `copiere` | Misiunea 4. Cere un dashboard plotly din trei grafice, salvat în `grafice/dashboard.html`. Lista de verificare din capitolul 6, de bifat. |
| `i-retine` | fără | „Ce iei cu tine”: agentul este la fel de bun ca funcțiile și descrierile pe care i le dai. Trimitere la capitolele 8 și 9. |

  - Note pentru profesor, după modelul Lecției 1 („Cum conduci”, „Întrebări pentru discuție”, „Ipoteze și limite”), plus durata fiecărui act din secțiunea 6 a specificației și un scenariu de rezervă pentru actul 6, dacă Pi nu merge la un student: lucru în perechi sau demonstrație la proiector.

- [ ] **Step 1: Verifică cifra din misiunea 3**

Run: `.venv-dev/bin/python -c "import pandas as pd; d=pd.read_csv('lectia-2/date/camara_saptamanal.csv'); x=d[(d.canal=='Reclame')&(d.luna=='noiembrie')]; print(round(x.cost_marketing.sum()/x.comenzi.sum(),2))"`. Expected: `58.74`. Dacă diferă, folosește valoarea afișată.

- [ ] **Step 2: Scrie proba**

```python
def test_toate_ecranele_exista_in_ordinea_din_plan(page, site):
    # lista completă de data-id: cele din Task 8, Task 9, p-predare, p-pornire, apoi cele șase de aici

def test_textele_de_copiat_ajung_in_clipboard(page, site): ...
def test_notele_profesorului_se_deschid(page, site): ...
def test_duratele_din_note_insumeaza_90(page, site): ...
```

- [ ] **Step 3: Rulează și verifică eșecul.** Expected: FAIL.
- [ ] **Step 4: Scrie ecranele și notele.**
- [ ] **Step 5: Rulează toate testele.** Expected: pass.
- [ ] **Step 6: Commit**

```bash
git add lectia-2/index.html teste-dev/lectia-2
git commit -m "Add Pi missions, closing screen and teacher notes"
```

---

### Task 12: Publicare și proba cap-coadă cu Pi

**Files:**
- Create: `lectia-2/PUBLICARE.md` (în afara arhivei studentului)
- Modify: `suport-curs/capitole/00-introducere.md` (secțiunea „Legătura cu lecția interactivă”, un paragraf despre Lecția 2)
- Test: `teste-dev/lectia-2/test_pachet.py`

**Interfaces:**
- Consumes: tot.
- Produces: instrucțiunile de publicare și lista de probă de dinainte de curs.

Presupunere, de confirmat cu Marius: publicarea se face ca la Lecția 1, prin Git din cPanel, de pe ramura `public-main`, unde `.cpanel.yml` copiază fișiere în `public_html`. Dacă se încarcă manual, pasul 2 se reduce la „urcă folderul `lectia-2/`”.

- [ ] **Step 1: Scrie testul de consistență pentru publicare**

```python
def test_pachet_zip_este_la_zi():
    # octeții din lectia-2/pachet.zip == cei produși acum de impacheteaza.py

def test_folderul_publicat_nu_are_fisiere_de_dezvoltare():
    # în lectia-2/ nu există __pycache__, .venv, jurnal.jsonl, jurnal.html, grafice/, solutii.py

def test_dimensiunea_folderului_este_raportata():
    # afișează MB total și MB pentru assets/python; pică peste 80 MB
```

- [ ] **Step 2: Rulează, repară ce pică, rulează toată suita**

Run: `node --test teste-dev/lectia-2/js/ && .venv-dev/bin/pytest teste-dev/lectia-2 -v`. Expected: toate trec.

- [ ] **Step 3: Scrie `PUBLICARE.md`**

Conține: comanda de reîmpachetare; liniile de adăugat în `.cpanel.yml` pe `public-main` (`/bin/cp -R lectia-2 <cale>` către rădăcina subdomeniului); verificarea că serverul trimite `application/wasm` pentru `.wasm` și ce rând de `.htaccess` (`AddType application/wasm .wasm`) se adaugă dacă nu; lista de probă de mai jos.

- [ ] **Step 4: Probă de mână, cu Pi adevărat**

Nu se poate automatiza; rezultatul se scrie în descrierea PR-ului.

1. Servește `lectia-2/` local, parcurge lecția cap-coadă într-un browser curat, cu rețeaua limitată la „3G rapid” din uneltele browserului. Notează cât durează până când Python e gata.
2. Drumul cu arhiva: descarcă, dezarhivează, urmează `p-pornire`, pornește `pi`, fă cele patru misiuni. Verifică `jurnal.html`.
3. Drumul cu mesajul: într-un folder gol pornește `pi`, lipește mesajul. Verifică: folderul apare, `camara.py` este identic cu cel din arhivă, testele rulează.
4. La misiunea 1, Pi folosește funcțiile din `camara.py`? Dacă nu, strânge regulile din `AGENTS.md` și reia.
5. Repetă pașii 2 și 3 pe Windows.

- [ ] **Step 5: Actualizează suportul de curs** cu paragraful despre Lecția 2.

- [ ] **Step 6: Commit**

```bash
git add lectia-2/PUBLICARE.md suport-curs/capitole/00-introducere.md teste-dev/lectia-2
git commit -m "Add publishing notes and pre-class checklist for lesson 2"
```

---

## Întrebări rămase pentru Marius

1. Ce model folosesc studenții în Pi? Proba din Task 12, pasul 4, trebuie făcută cu același model.
2. Publicare prin Git din cPanel, ca la Lecția 1, sau încărcare manuală? Planul presupune prima variantă.
3. Distribuția Python pentru browser se comite în depozit (zeci de MB). Dacă nu vrei asta în Git, alternativa este un pas de descărcare pe server la publicare.
