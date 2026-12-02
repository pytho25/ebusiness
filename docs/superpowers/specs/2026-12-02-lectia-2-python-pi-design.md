# Lecția 2: de la gesturi la funcții Python și la lucrul cu Pi

Document de design. Data: 2 decembrie 2026. Stare: propus, în așteptarea aprobării. Versiunea 2 (lecția rulează online, ca Lecția 1; predarea către Pi se face la un slide anume).

## 1. Intenție

Lecția 2 este o prezentare interactivă web, la fel ca Lecția 1: se deschide de pe subdomeniu și merge direct în browser, fără instalare. Studenții fac lucruri cu mâna. Pornesc de la gesturi simple (trag, selectează), urcă treptat până completează funcții Python. La un slide anume primesc ce au construit, ca arhivă sau ca mesaj de dat lui Pi, și continuă în Pi, pe calculatorul lor, peste funcțiile scrise de ei.

De ce: după Lecția 1 studenții știu ce s-a întâmplat cu Cămara de la Dunăre și de ce. Lecția 2 le dă destul Python cât să refacă singuri calculul și, mai ales, cât să poată verifica un agent care lucrează în locul lor. Ideea de reținut: agentul este la fel de bun ca funcțiile și descrierile pe care i le dai.

Pentru cine: studenții disciplinei E-Business și Vizualizarea Datelor. Au Python și Pi instalate pe calculatorul propriu. Nu se presupune experiență de programare.

## 2. Scopuri, non-scopuri, anti-scopuri

**Scopuri**

- O singură lecție de aproximativ 90 de minute, condusă de profesor, parcursă individual.
- Aceeași experiență ca Lecția 1: un link, ecrane, activități, note pentru profesor.
- Complexitatea crește în trepte mici: gest, selecție, gol de completat, linii de aranjat, corp de funcție scris.
- Studentul termină partea din pagină cu patru funcții proprii care trec teste și dau cifrele din Lecția 1.
- La slide-ul de predare, studentul ia cu el exact funcțiile lui și le dă lui Pi.
- Totul stă într-un singur folder autonom, publicat pe subdomeniu.

**Non-scopuri (prima versiune)**

- Server propriu, conturi, echipe, clasament, ecran de profesor.
- Pagina să vadă în timp real ce face Pi pe calculatorul studentului.
- A treia bibliotecă de grafice (seaborn și altele).
- Înlocuirea capitolului 8 din suportul de curs. Lecția trimite la el.

**Anti-scopuri (eșec chiar dacă tehnic funcționează)**

- Studentul trebuie să instaleze ceva ca să parcurgă partea din pagină.
- Pagina încarcă resurse de pe alt domeniu (CDN, fonturi externe).
- Studentul ajunge la Pi cu funcții generice, nu cu ale lui.
- Pi rescrie calculele de la zero și ocolește funcțiile studentului.
- Pregătirea folderului pentru Pi durează mai mult de 5 minute.
- Apar date personale ale studenților în vreun fișier al lecției.

## 3. Constrângeri

- Un folder, toate resursele în el. Găzduire statică pe subdomeniu; serverul nu rulează cod.
- Pe calculatorul studentului există Python (minim 3.11) și Pi (Pi cere Node 22.19 sau mai nou).
- Aceeași afacere fictivă și aceleași cifre ca în Lecția 1 și în suportul de curs: `camara_saptamanal.csv`, rezultat simplificat 18.088 lei în septembrie și 6.758 lei în noiembrie.
- Costurile fixe lunare de 10.000 lei nu sunt în CSV. Stau într-o constantă cu nume, ca în capitolul 8.
- Textul lecției este în română. Windows și macOS, ambele.

## 4. Abordări luate în calcul

**A. Pagină online, predare către Pi la un slide (aleasă).** Lecția merge în browser, de pe subdomeniu. Python rulează în pagină. La slide-ul de predare, studentul descarcă arhiva cu funcțiile lui sau copiază un mesaj pentru Pi. Restul se întâmplă în terminal.

**B. Folder local cu server, dublu sens.** Lecția pornește de pe calculatorul studentului, iar pagina arată în timp real ce face Pi. Propusă inițial, respinsă de Marius: prea departe de felul în care merge Lecția 1 și cere pornire locală înainte de primul ecran.

**C. Pagină online fără Python real.** Răspunsurile se verifică prin potrivire de text, ca la un test grilă. Respinsă (decizia mea): la treapta de scris funcții, studentul trebuie să vadă codul lui rulând și greșind cu adevărat.

Ales de Marius: A.

## 5. Cum arată pentru student

1. Deschide linkul lecției. Vede primul ecran, ca la Lecția 1.
2. Parcurge actele 1 până la 5 în pagină.
3. Ajunge la slide-ul „Ia-ți munca la Pi”. Are două butoane.
4. Deschide un terminal, pornește `pi`, continuă cu misiunile de pe ecranele următoare.

```
+---------------------------------------------------------------+
|  Ia-ți munca la Pi                               ecran 24/30  |
+---------------------------------------------------------------+
|  Ai scris 4 funcții. Acum le primește un agent.               |
|                                                               |
|  [ Descarcă arhiva mea ]     camara-lectia-2.zip              |
|     conține funcțiile tale, datele, testele și regulile       |
|                                                               |
|  sau                                                          |
|                                                               |
|  [ Copiază mesajul pentru Pi ]                                |
|     îl lipești în Pi, iar Pi își pregătește singur folderul   |
|                                                               |
|  ✔ rezultat_lunar   ✔ venit_pe_canal                          |
|  ✔ rata_conversie   ✘ grafic_canale  (neterminată, se trimite |
|                                       scheletul)              |
+---------------------------------------------------------------+
```

## 6. Parcursul lecției

| Act | Durată | Concepte Python | Elemente interactive | Ce rămâne |
|---|---|---|---|---|
| Deschidere | 5 min | de ce cod, după Lecția 1 | predicție | întrebarea lecției |
| 1. Valori | 8 min | variabile, tipuri, operații, liste, dicționare | glisor legat de cod, sortare în coșuri, click pe elementul cerut | vocabular |
| 2. Decizii și repetiții | 10 min | `if`, comparații, `for` | predicție înainte de rulare, execuție pas cu pas, gol de completat | regula „săptămână pe pierdere” |
| 3. Tabelul | 15 min | pandas: citire, coloane, filtrare, coloană calculată, `groupby` | click pe celulă sau coloană, selecție de canal și lună, gol de completat, constructor de interogare | tabloul lunar, verificat cu cifrele din Lecția 1 |
| 4. Funcții | 17 min | `def`, parametri, `return`, docstring, citirea unei erori | aranjează liniile, găsește greșeala, scrie corpul cu teste, indicii în trepte | `rezultat_lunar`, `venit_pe_canal`, `rata_conversie` |
| 5. Grafice | 12 min | matplotlib | potrivește întrebarea cu tipul de grafic, gol în `ax.bar(...)`, repară axa trunchiată | `grafic_canale` |
| Predare | 5 min | folder, fișier `.py`, terminal | slide-ul „Ia-ți munca la Pi” | folderul pregătit |
| 6. Pi | 15 min | funcția ca unealtă, descrierea ca interfață, plotly | misiuni cu text de copiat, ghicește apelul, bifă proprie | răspuns, funcție delegată, mini dashboard |
| Încheiere | 3 min | | ecran „Ce iei cu tine” | |

Reguli de construcție a actelor:

- Fiecare ecran cere un singur gest nou față de cel dinainte.
- Golurile completate la actele 2 și 3 reapar ca linii în funcțiile de la actul 4.
- Docstring-ul scris la actul 4 este exact textul după care Pi alege funcția la actul 6.
- Actul 5 continuă ecranul „Graficul care păcălește: axa trunchiată” din Lecția 1.
- plotly apare doar în partea cu Pi: graficul static făcut de mână în pagină devine interactiv când îl cere agentului.

Cele patru misiuni de la actul 6. Pagina dă textul de copiat și spune la ce să se uite studentul; verificarea o face el.

1. **Întreabă.** „De ce a scăzut rezultatul în noiembrie?” Pi răspunde folosind funcțiile studentului.
2. **Sabotează.** Studentul cere lui Pi să strice `rata_conversie` într-un fel anume, pune aceeași întrebare, vede răspunsul greșit dat cu încredere. Apoi cere repararea.
3. **Deleagă.** Cere o funcție nouă (de exemplu `cost_pe_comanda`). O citește și cere un test pentru ea, cu valoarea așteptată calculată de el.
4. **Construiește.** Cere un mic dashboard interactiv din trei grafice și îl judecă după lista de verificare din capitolul 6.

## 7. Arhitectură

### Folderul publicat

```
lectia-2/
  index.html            prezentarea, structura și stilul Lecției 1
  assets/               css, js, fonturi, imagini
  assets/python/        Python pentru browser (Pyodide) cu pandas și matplotlib, găzduit local
  date/
    camara_saptamanal.csv
  pachet/               ce pleacă la student, fără funcțiile lui
    AGENTS.md           regulile pentru Pi
    CITESTE.md          pașii, pe scurt
    requirements.txt    pandas, matplotlib, plotly
    _lectie.py          jurnalul de apeluri; nu se editează
    teste/              verificările funcțiilor
    date/camara_saptamanal.csv
  pachet.zip            același conținut, pentru descărcare de către Pi
```

Nu există server propriu. Tot ce se întâmplă în pagină se întâmplă în browserul studentului.

### Python în pagină

- Rulează în browser, cu Pyodide găzduit în folder. Fără CDN.
- Se încarcă abia la primul ecran care are nevoie de el (actul 2 sau 3), cu indicator de progres. Actul 1 merge fără.
- Codul studentului și testele rulează acolo. Graficele matplotlib apar ca imagine în pagină.
- Progresul și funcțiile scrise se păstrează în browser, ca la o reîncărcare să nu se piardă.

### Slide-ul de predare: două drumuri, același rezultat

**Arhiva.** Pagina construiește în browser `camara-lectia-2.zip`: conținutul din `pachet/` plus `camara.py` cu funcțiile studentului. Studentul dezarhivează, deschide terminalul în folder, scrie `pi`.

**Mesajul pentru Pi.** Pagina compune un text de copiat. El conține adresa `pachet.zip` de pe subdomeniu și funcțiile studentului, scrise direct în mesaj. Lipit în Pi, îi cere:

1. să descarce și să dezarhiveze pachetul într-un folder nou;
2. să scrie `camara.py` cu funcțiile din mesaj, neschimbate;
3. să creeze mediul Python și să instaleze `requirements.txt`;
4. să ruleze testele și să spună ce a trecut și ce nu.

Funcțiile neterminate pleacă sub formă de schelet, marcate ca atare.

Ambele drumuri duc la același folder. Mesajul are un avantaj didactic: studentul vede un agent pregătindu-și singur mediul.

### În folderul studentului

- `AGENTS.md` cere lui Pi: să folosească funcțiile din `camara.py` și să nu refacă aceleași calcule altfel; să salveze graficele în `grafice/`; să pună docstring pe orice funcție nouă; să nu modifice `_lectie.py`, `teste/` și datele; să răspundă în română.
- Funcțiile din `camara.py` poartă un decorator din `_lectie.py`. Fiecare apel adaugă o linie într-un jurnal și reface `jurnal.html`, o pagină simplă pe care studentul o deschide cu dublu click și care se reîmprospătează singură. Așa se vede ce funcții a chemat Pi, fără server.
- plotly salvează HTML cu biblioteca inclusă, fără CDN.

## 8. Publicarea pe subdomeniu

- Folderul `lectia-2/` se urcă întreg. Este static.
- Un script de împachetare din depozit face `pachet.zip` din `pachet/`, ca cele două să nu se despartă.

## 9. Riscuri

| Risc | Răspuns |
|---|---|
| Python pentru browser este mare (zeci de MB) | Găzduit local, încărcat o singură dată, păstrat în memoria browserului; încărcare pornită din timp, în fundal, în actul 1 |
| Diferențe între Python din browser și cel local | Funcțiile folosesc doar operații de bază din pandas și matplotlib; aceleași teste rulează în ambele locuri |
| Pi nu respectă `AGENTS.md` sau mesajul | Reguli scurte și explicite; arhiva rămâne drumul sigur; profesorul are un scenariu de rezervă |
| Pi se poartă diferit în funcție de modelul studentului | Actul 6 se testează cu modelul folosit de studenți (vezi secțiunea 12) |
| Instalarea dependențelor locale eșuează | Intervale de versiuni pentru Python 3.11 și mai nou; pasul poate fi făcut înainte de curs |
| Studentul închide pagina și pierde funcțiile | Păstrare în browser și buton de descărcare disponibil oricând din meniu |
| Mesajul pentru Pi cere descărcare și rulare de cod | Adresa este doar subdomeniul lecției; mesajul spune clar ce face fiecare pas; Pi cere oricum confirmare după setările studentului |

## 10. Ce rămâne la constructor

- Textul exact al fiecărui ecran, al exercițiilor și al mesajului pentru Pi.
- Numărul de ecrane din fiecare act, în limita duratelor de mai sus.
- Conținutul testelor și al indiciilor.
- Detaliile vizuale, pornind de la Lecția 1.
- Note pentru profesor, după modelul Lecției 1.

## 11. Decizii luate de mine, de verificat

1. Python rulează cu adevărat în pagină (Pyodide găzduit local), nu se simulează.
2. Slide-ul de predare oferă ambele drumuri: arhivă și mesaj pentru Pi.
3. Arhiva se construiește în browser și conține funcțiile studentului.
4. Pagina nu vede ce face Pi. În schimb, în folderul studentului există `jurnal.html`.
5. matplotlib în pagină, plotly doar în partea cu Pi, fără seaborn.
6. Patru funcții: `rezultat_lunar`, `venit_pe_canal`, `rata_conversie`, `grafic_canale`.
7. Durată țintă 90 de minute, împărțită ca în secțiunea 6.
8. Lecția 2 stă în `lectia-2/` în acest depozit, lângă `lectia-1-interactiva/`.
9. La actul 6 studentul lucrează doar prin Pi, nu are nevoie de alt editor.

## 12. Întrebări deschise

1. Ce model și ce furnizor folosesc studenții în Pi, și sunt deja autentificați? De răspuns depind formularea din `AGENTS.md` și din mesaj, și cu ce se testează actul 6.
2. Cum se publică pe subdomeniu: prin Git din cPanel, ca Lecția 1 (ramura `public-main`, fișierul `.cpanel.yml`), sau încărcare manuală? `.gitignore` exclude acum `*.zip`, deci la publicarea prin Git `pachet.zip` trebuie fie construit pe server, fie exceptat.
