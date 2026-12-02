# Lecția 2: de la gesturi la funcții Python și la lucrul cu Pi

Document de design. Data: 2 decembrie 2026. Stare: propus, în așteptarea aprobării.

## 1. Intenție

Lecția 2 este o prezentare interactivă web, în stilul Lecției 1, în care studenții fac lucruri cu mâna. Pornesc de la gesturi simple (trag, selectează), urcă treptat până completează funcții Python, apoi deschid agentul Pi în același folder și lucrează cu el peste funcțiile scrise de ei.

De ce: după Lecția 1 studenții știu ce s-a întâmplat cu Cămara de la Dunăre și de ce. Lecția 2 le dă destul Python cât să refacă singuri calculul și, mai ales, cât să poată verifica un agent care lucrează în locul lor. Ideea de reținut: agentul este la fel de bun ca funcțiile și descrierile pe care i le dai.

Pentru cine: studenții disciplinei E-Business și Vizualizarea Datelor. Au Python și Pi instalate pe calculatorul propriu. Nu se presupune experiență de programare.

## 2. Scopuri, non-scopuri, anti-scopuri

**Scopuri**

- O singură lecție de aproximativ 90 de minute, condusă de profesor, parcursă individual de fiecare student pe calculatorul lui.
- Complexitatea crește în trepte mici: gest, selecție, gol de completat, linii de aranjat, corp de funcție scris.
- Studentul termină cu patru funcții proprii care trec teste și dau cifrele din Lecția 1.
- Pi lucrează în același folder, iar pagina arată în timp real ce a făcut Pi.
- Totul stă într-un singur folder autonom, publicat pe un subdomeniu, de unde studenții descarcă tot ce le trebuie.

**Non-scopuri (prima versiune)**

- Ecran de profesor, conturi, echipe, clasament.
- A treia bibliotecă de grafice (seaborn și altele).
- Înlocuirea capitolului 8 din suportul de curs. Lecția trimite la el.
- Rularea completă a lecției direct de pe subdomeniu, fără descărcare.

**Anti-scopuri (eșec chiar dacă tehnic funcționează)**

- Studentul pierde mai mult de 10 minute cu pornirea mediului.
- Pagina depinde de internet în timpul lecției (CDN, fonturi externe).
- Pi rescrie calculele de la zero și ocolește funcțiile studentului.
- Serverul local acceptă conexiuni de pe rețea.
- Apar date personale ale studenților în vreun fișier al lecției.

## 3. Constrângeri

- Un folder, toate resursele în el. Nicio resursă încărcată de pe alt domeniu.
- Găzduire statică pe subdomeniu. Serverul de acolo nu rulează cod.
- Pe calculatorul studentului există Python și Pi (Pi cere Node 22.19 sau mai nou). Versiunea minimă de Python acceptată este 3.11; `porneste.py` refuză versiuni mai vechi cu un mesaj clar în română.
- Costurile fixe lunare de 10.000 lei nu sunt în CSV. Stau într-o constantă cu nume, ca în capitolul 8, altfel cifrele din Lecția 1 nu ies.
- Aceeași afacere fictivă și aceleași cifre ca în Lecția 1 și în suportul de curs: `camara_saptamanal.csv`, rezultat simplificat 18.088 lei în septembrie și 6.758 lei în noiembrie.
- Textul lecției este în română.
- Windows și macOS, ambele.

## 4. Abordări luate în calcul

**A. Export, sens unic.** Pagina stă online, studentul apasă „Descarcă proiectul” și continuă în terminal. Simplu de construit. Pagina și Pi nu se mai văd una pe alta, iar studentul pierde ghidajul exact la partea cea mai grea.

**B. Folder local, dublu sens (aleasă).** Lecția rulează dintr-un folder de pe calculatorul studentului, cu un server local mic. Pagina scrie funcțiile în fișiere reale. Pi lucrează în același folder. Pagina afișează jurnalul de apeluri, graficele produse de Pi și misiunile bifate.

Ales de Marius: B, cu cerința ca totul să fie într-un folder publicat pe subdomeniu, descărcabil.

**Variante respinse în interiorul lui B (decizii ale mele)**

- Python în browser (Pyodide) pentru primele acte. Respins: ar exista două medii Python, cel din browser și cel local, iar Pi îl vede doar pe al doilea. În plus, zeci de MB de resurse.
- Server local în Node. Respins: Python există deja și este chiar subiectul lecției. Un singur mediu de rulare.
- Extensie Pi cu unelte proprii. Respins: se scrie în TypeScript și ascunde mecanismul. Fișiere simple plus `AGENTS.md` sunt mai ușor de explicat.

## 5. Cum arată pentru student

1. Deschide subdomeniul. Vede o pagină scurtă: ce este lecția, butonul de descărcare, trei pași de pornire.
2. Descarcă `lectia-2.zip`, dezarhivează.
3. Pornește lecția cu dublu click pe `porneste` (sau `python porneste.py`). Prima pornire pregătește mediul, apoi se deschide browserul la adresa locală.
4. Parcurge actele 1 până la 5 în pagină.
5. La actul 6 deschide un terminal în același folder și scrie `pi`. Pagina trece în modul „alături de Pi”.

```
+--------------------------------------------+---------------------+
|  Actul 4 · Funcții            ecran 3 / 6  |  Progres  ▓▓▓▓░░    |
+--------------------------------------------+---------------------+
|  Completează corpul funcției               |  Teste              |
|                                            |  ✔ canal Căutare    |
|  def rata_conversie(df, canal):            |  ✘ toate canalele   |
|      """Câte comenzi la 100 de vizite."""  |  ○ canal inexistent |
|      [ zona de scris                    ]  |                     |
|                                            |  Indiciu 1 din 3    |
|  [ Rulează ]                               |                     |
+--------------------------------------------+---------------------+

Actul 6, alături de Pi:
+----------------------+-------------------------------------------+
|  Misiuni             |  Jurnal de apeluri                        |
|  ✔ Întreabă          |  14:02 pi  rezultat_lunar("noiembrie")    |
|  ○ Sabotează         |            -> 6758.0                      |
|  ○ Deleagă           |  14:02 pi  venit_pe_canal("noiembrie")    |
|  ○ Construiește      |            -> 4 rânduri                   |
+----------------------+-------------------------------------------+
|  Grafice produse de Pi                                           |
|  [ canale_noiembrie.png ]  [ cascada.html ]                      |
+------------------------------------------------------------------+
```

## 6. Parcursul lecției

| Act | Durată | Concepte Python | Elemente interactive | Ce rămâne |
|---|---|---|---|---|
| Pornire | 10 min | folder, terminal, ce este un fișier `.py` | listă de verificare care se bifează singură (Python, dependențe, date, Pi instalat) | mediul pornit |
| 1. Valori | 8 min | variabile, tipuri, operații, liste, dicționare | glisor legat de cod, sortare în coșuri, click pe elementul cerut | vocabular |
| 2. Decizii și repetiții | 10 min | `if`, comparații, `for` | predicție înainte de rulare, execuție pas cu pas, gol de completat | regula „săptămână pe pierdere” |
| 3. Tabelul | 15 min | pandas: citire, coloane, filtrare, coloană calculată, `groupby` | click pe celulă sau coloană, selecție de canal și lună, gol de completat, constructor de interogare | tabloul lunar, verificat cu cifrele din Lecția 1 |
| 4. Funcții | 17 min | `def`, parametri, `return`, docstring, citirea unei erori | aranjează liniile, găsește greșeala, scrie corpul cu teste, indicii în trepte | `rezultat_lunar`, `venit_pe_canal`, `rata_conversie` |
| 5. Grafice | 12 min | matplotlib, apoi plotly | potrivește întrebarea cu tipul de grafic, gol în `ax.bar(...)`, repară axa trunchiată, același grafic cu hover | `grafic_canale` |
| 6. Pi | 15 min | funcția ca unealtă, descrierea ca interfață | misiuni, ghicește apelul, jurnal de apeluri, galerie de grafice | răspuns, funcție delegată, mini dashboard |
| Încheiere | 3 min | | ecran „Ce iei cu tine” | |

Reguli de construcție a actelor:

- Fiecare ecran cere un singur gest nou față de cel dinainte.
- Golurile completate la actele 2 și 3 reapar ca linii în funcțiile de la actul 4. Studentul recunoaște ce a mai făcut.
- Docstring-ul scris la actul 4 este exact textul după care Pi alege funcția la actul 6.
- Actul 5 continuă ecranul „Graficul care păcălește: axa trunchiată” din Lecția 1.

Cele patru misiuni de la actul 6:

1. **Întreabă.** „De ce a scăzut rezultatul în noiembrie?” Pi răspunde folosind funcțiile studentului.
2. **Sabotează.** Studentul strică intenționat `rata_conversie`, pune aceeași întrebare, vede răspunsul greșit dat cu încredere. Apoi repară.
3. **Deleagă.** Cere lui Pi o funcție nouă (de exemplu `cost_pe_comanda`). Studentul o citește și îi scrie un test.
4. **Construiește.** Cere un mic dashboard din trei grafice și îl judecă după lista de verificare din capitolul 6.

Unde editează studentul la actul 6: tot în pagină. Pagina are un editor simplu pentru orice funcție din `camara.py`, inclusiv cele adăugate de Pi, și pentru testele studentului. Studentul nu are nevoie de alt editor. Testele scrise de student stau în `teste_mele/`; folderul `teste/` rămâne al lecției și nu se atinge.

## 7. Arhitectură

### Folderul

```
lectia-2/
  index.html            prezentarea, un singur fișier, stilul Lecției 1
  assets/               css, js, fonturi, imagini (nimic extern)
  porneste.py           pregătește mediul și pornește serverul local
  porneste.command      dublu click pe macOS
  porneste.bat          dublu click pe Windows
  requirements.txt      pandas, matplotlib, plotly, cu versiuni fixate
  date/
    camara_saptamanal.csv
  camara.py             funcțiile studentului (schelet la început)
  _lectie.py            jurnalul de apeluri și ajutoare; nu se editează
  teste/                verificările funcțiilor, ale lecției
  teste_mele/           testele scrise de student la actul 6
  AGENTS.md             regulile pentru Pi
  CITESTE.md            pașii de pornire, pe scurt
  lectia-2.zip          arhiva folderului; există doar pe subdomeniu
```

Fișiere generate în timpul lecției, în același folder: `.venv/`, `jurnal.jsonl`, `grafice/`, `progres.json`.

### Două moduri ale aceleiași pagini

`index.html` întreabă la încărcare dacă există serverul local.

- **Online (subdomeniu):** nu există. Pagina arată prezentarea lecției, butonul de descărcare și pașii de pornire. Exercițiile nu rulează.
- **Local:** există. Pagina arată lecția completă.

Un singur `index.html` pentru ambele, ca folderul publicat să fie identic cu cel descărcat.

### Serverul local (`porneste.py`)

- La prima pornire creează `.venv` și instalează `requirements.txt`. Aceasta este singura dată când e nevoie de internet.
- Ascultă doar pe `127.0.0.1`. Refuză cereri cu alt `Host` sau `Origin`.
- Servește fișierele statice și un API mic:
  - rulează un fragment de cod (actele 1 până la 3), în proces separat, cu limită de timp;
  - salvează corpul unei funcții în `camara.py` și rulează testele ei;
  - întoarce jurnalul, lista de grafice și progresul;
  - salvează progresul.
- Doar biblioteca standard Python pentru server. Dependențele instalate sunt cele trei folosite în lecție.

### Jurnalul de apeluri

Funcțiile din `camara.py` poartă un decorator din `_lectie.py`. La fiecare apel, decoratorul adaugă o linie în `jurnal.jsonl`: ora, sursa (pagină sau Pi), numele funcției, argumentele pe scurt, rezultatul pe scurt sau eroarea. Sursa se distinge printr-o variabilă de mediu pusă de server când rulează el codul; orice alt apel este considerat venit de la Pi.

Pagina citește jurnalul periodic și îl afișează.

### Legătura cu Pi

Pi nu primește nimic special. Pornește în folder, citește `AGENTS.md` și lucrează cu fișierele. `AGENTS.md` îi cere:

- să folosească funcțiile din `camara.py` și să nu refacă aceleași calcule altfel;
- să ruleze Python din `.venv`;
- să salveze graficele în `grafice/` (PNG pentru matplotlib, HTML autonom pentru plotly);
- să pună decoratorul și un docstring pe orice funcție nouă;
- să nu modifice `_lectie.py`, `teste/`, `teste_mele/` și datele;
- să răspundă în română.

Pagina deduce misiunile din ce vede pe disc: apeluri cu sursa Pi în jurnal, un test care pică urmat de un apel, o funcție nouă în `camara.py` cu un test pentru ea în `teste_mele/`, cel puțin trei figuri în `grafice/`. Fiecare misiune are și un buton „bifează manual”, pentru că răspunsurile lui Pi variază.

### Grafice fără internet

- matplotlib cu backend fără fereastră, rezultat PNG.
- plotly salvat ca HTML cu biblioteca JavaScript inclusă din pachetul instalat, fără CDN.

## 8. Publicarea pe subdomeniu

- Folderul `lectia-2/` se urcă întreg, plus `lectia-2.zip` făcut din același folder.
- Un script de împachetare din depozit produce arhiva, ca zip-ul și folderul publicat să nu se despartă.
- Arhiva nu conține `.venv/`, `jurnal.jsonl`, `grafice/`, `progres.json`.

## 9. Riscuri

| Risc | Răspuns |
|---|---|
| Instalarea dependențelor eșuează sau durează | Intervale de versiuni care se instalează pe Python 3.11 și mai nou, verificate pe Windows și macOS; mesaje clare în română; pas de pornire făcut înainte de curs ca temă |
| Pe Windows comanda este `py`, nu `python` | `porneste.bat` încearcă ambele |
| Portul este ocupat | Serverul încearcă următoarele porturi și afișează adresa |
| Pi nu respectă `AGENTS.md` | Reguli scurte și explicite; misiunile pot fi bifate manual; profesorul are un scenariu de rezervă |
| Pi se poartă diferit în funcție de modelul ales de student | Actul 6 se testează cu modelul pe care îl folosesc studenții (de stabilit, vezi secțiunea 12); detecția automată a misiunilor este ajutor, nu condiție |
| Studentul strică `camara.py` dincolo de reparat | Buton „Readu scheletul” pentru fiecare funcție |
| Cod rulat local din pagină | Server doar pe 127.0.0.1, verificare de `Host` și `Origin`, limită de timp pe execuție |

## 10. Ce rămâne la constructor

- Textul exact al fiecărui ecran și al exercițiilor.
- Numărul de ecrane din fiecare act, în limita duratelor de mai sus.
- Conținutul testelor și al indiciilor.
- Detaliile vizuale, pornind de la Lecția 1.
- Forma exactă a API-ului local și felul în care pagina află noutăți (interogare periodică sau flux).
- Note pentru profesor, după modelul Lecției 1.

## 11. Decizii luate de mine, de verificat

1. Pagina de pe subdomeniu este doar prezentare și descărcare; exercițiile rulează numai local.
2. Server local în Python, nu în Node.
3. Fără Python în browser.
4. matplotlib și plotly, fără seaborn.
5. Patru funcții: `rezultat_lunar`, `venit_pe_canal`, `rata_conversie`, `grafic_canale`.
6. Durată țintă 90 de minute, împărțită ca în tabelul din secțiunea 6.
7. Fără ecran de profesor în prima versiune.
8. Lecția 2 stă în `lectia-2/` în acest depozit, lângă `lectia-1-interactiva/`.
9. Python minim 3.11.
10. La actul 6 studentul editează în pagină, nu în alt editor; testele lui stau în `teste_mele/`.
11. Lista de pornire verifică doar că Pi este instalat. Autentificarea la un model rămâne în grija studentului, înainte de curs.

## 12. Întrebări deschise

1. Ce model și ce furnizor folosesc studenții în Pi, și sunt deja autentificați? De răspuns depind formularea din `AGENTS.md` și cu ce se testează actul 6.
2. Cum se publică pe subdomeniu: prin Git din cPanel, ca Lecția 1 (ramura `public-main`, fișierul `.cpanel.yml`), sau încărcare manuală? `.gitignore` exclude acum `*.zip`, deci la publicarea prin Git arhiva trebuie fie construită pe server, fie exceptată.
