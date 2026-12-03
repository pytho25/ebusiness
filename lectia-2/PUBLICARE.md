# Publicarea Lecției 2

Lecția 2 este un site static: folderul `lectia-2/` se servește așa cum este, fără build și fără cod pe server. Pyodide (Python în browser) este inclus în `assets/python/`, nu se încarcă de la alt domeniu.

Acest fișier nu intră în `pachet.zip` (arhiva studentului se face doar din `lectia-2/pachet/`).

## 1. Înainte de publicare

Din rădăcina depozitului:

```bash
node --test 'teste-dev/lectia-2/js/*.test.mjs'
.venv-dev/bin/pytest teste-dev/lectia-2 -q
```

Suita Python durează cam 3 minute. Dacă s-a schimbat ceva în `lectia-2/pachet/`, reîmpachetează arhiva, apoi rulează din nou testele (testul `test_pachet_zip_este_la_zi` pică dacă `pachet.zip` sau `pachet/continut.json` sunt depășite):

```bash
.venv-dev/bin/python scripts/impacheteaza.py
```

Mediul de dezvoltare `.venv-dev` (Python 3.12) se creează cu `uv venv --python 3.12 .venv-dev`, apoi `uv pip install --python .venv-dev/bin/python -r teste-dev/lectia-2/requirements.txt` și `.venv-dev/bin/playwright install chromium`.

## 2. Mărime

Folderul `lectia-2/` are în jur de 30 MB, aproape tot în `assets/python` (distribuția Pyodide, comisă în git, cam 30 MB). Testul `test_dimensiunea_folderului_este_raportata` afișează cifrele exacte în rezumatul din terminal (secțiunea „publicare”, fără `-s`) și le pune în mesajul de eroare; verifică și că `assets/python` are între 20 și 60 MB; pică peste 80 MB. Primul clone al depozitului și primul deploy sunt mai lente din cauza acestor fișiere.

## 3. Varianta A: Git din cPanel (ca la Lecția 1)

Presupunere de confirmat: publicarea se face prin Git Version Control din cPanel, de pe ramura `public-main`, unde `.cpanel.yml` copiază fișierele în rădăcina subdomeniului (sau într-un folder din `public_html`).

1. Adu modificările pe `public-main` (ramura de publicare), fără alte fișiere de dezvoltare decât cele deja prezente acolo.
2. În `.cpanel.yml` de pe `public-main` adaugă pașii pentru Lecția 2. La Lecția 1 se copiază fișiere individuale; aici folderul se copiază recursiv:

```yaml
    - export DEPLOYPATH_L2=${HOME:-/home/$(whoami)}/<cale-subdomeniu>/
    - /bin/mkdir -p $DEPLOYPATH_L2
    - /bin/cp -R lectia-2/. $DEPLOYPATH_L2
```

   `<cale-subdomeniu>` este folderul rădăcină al subdomeniului (de exemplu un folder din `public_html`). Sintaxa `lectia-2/.` copiază conținutul folderului, nu folderul în sine.
3. În cPanel, la Git Version Control, apasă Update from Remote, apoi Deploy HEAD Commit.
4. Verifică adresa publică (secțiunea 5).

## 4. Varianta B: încărcare manuală

Urcă conținutul folderului `lectia-2/` (inclusiv `assets/`, `pachet/`, `date/`, `pachet.zip` și `index.html`) în folderul rădăcină al subdomeniului, prin File Manager sau SFTP. Nu urca folderele `__pycache__`. Fișierele `PUBLICARE.md` și `assets/js/package.json` pot rămâne sau lipsi, nu sunt folosite de pagină.

## 5. Configurarea serverului

Pyodide are nevoie de două tipuri MIME. Verifică-le după publicare, cu adresa reală a lecției:

```bash
curl -I https://<adresa-lectiei>/assets/python/pyodide.asm.wasm
curl -I https://<adresa-lectiei>/assets/python/pyodide.mjs
```

Primul răspuns trebuie să aibă `Content-Type: application/wasm`. Al doilea (la fel `pyodide.asm.mjs`) trebuie să aibă `Content-Type: text/javascript` (sau `application/javascript`). Dacă tipul lipsește sau este `application/octet-stream`, adaugă în `.htaccess` din rădăcina lecției:

```apache
AddType application/wasm .wasm
AddType text/javascript .mjs
```

Pyodide are cam 30 MB, deci serverul trebuie să comprime `.wasm` și `.mjs`. Verifică:

```bash
curl -I -H "Accept-Encoding: gzip, br" https://<adresa-lectiei>/assets/python/pyodide.asm.wasm
curl -I -H "Accept-Encoding: gzip, br" https://<adresa-lectiei>/assets/python/pyodide.mjs
```

Răspunsul trebuie să aibă `Content-Encoding: gzip` (sau `br`). Dacă lipsește, adaugă în `.htaccess`:

```apache
AddOutputFilterByType DEFLATE application/wasm text/javascript
```

## 6. Observații pentru curs

- Lecția se deschide de la o adresă `http://` sau `https://`, nu direct de pe disc (`file:`). Pe `file:` Python nu pornește, iar arhiva și mesajul pentru Pi nu se pot construi.
- Drumul cu mesajul pentru Pi pune în mesaj adresa publică a lui `pachet.zip`, deci lecția trebuie publicată la o adresă pe care studenții o pot deschide din terminal (ei descarcă arhiva de acolo).
- Prima încărcare a lui Python poate dura mult pe conexiuni lente: limita de încărcare este de 300 de secunde (5 minute), pentru că o clasă întreagă poate descărca în același timp cei cam 30 MB de Pyodide de pe o găzduire partajată, iar un fișier tăiat la limită nu intră în cache. Dacă se depășește, pagina arată un buton de reîncercare, iar reîncercarea refolosește fișierele deja descărcate din cache.

## 7. Lista de probă dinainte de curs

Se face de mână, cu Pi adevărat și cu același model pe care îl folosesc studenții. Rezultatul se notează în descrierea PR-ului.

1. Servește `lectia-2/` (local sau de la adresa publică) și parcurge lecția cap-coadă într-un browser curat, cu rețeaua limitată la „3G rapid” din uneltele browserului. Notează cât durează până când Python e gata.
2. Drumul cu arhiva: descarcă arhiva, dezarhiveaz-o, urmează ecranul „Pornește Pi în folderul tău”, pornește `pi` și fă cele patru misiuni. Verifică `jurnal.html`.
3. Drumul cu mesajul: într-un folder gol pornește `pi` și lipește mesajul. Verifică: folderul apare, `camara.py` este identic cu cel din arhivă, testele rulează.
4. La misiunea 1, Pi folosește funcțiile din `camara.py`? Dacă nu, strânge regulile din `AGENTS.md` și reia.
5. Repetă pașii 2 și 3 pe Windows.
