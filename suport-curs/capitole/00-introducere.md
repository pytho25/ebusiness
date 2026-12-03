# E-Business și Vizualizarea Datelor

**Suport de curs**

Construit pe baza prezentărilor de curs ale disciplinei (titular: Marius Geru) și completat cu surse externe verificate, citate la finalul fiecărui capitol.

Versiune: noiembrie 2026

---

## Cum folosești acest suport

Suportul are nouă capitole și trei anexe. Primele patru capitole explică felul în care funcționează o afacere digitală. Următoarele patru arată cum măsori ce se întâmplă în ea și cum prezinți datele. Ultimul capitol leagă totul de decizie: ce faci cu ce ai aflat și cum verifici dacă a mers.

Fiecare capitol are aceeași structură:

- **Ce vei putea face după acest capitol:** obiectivele, formulate ca lucruri pe care le poți face, nu ca teme de memorat.
- **Conținutul**, cu exemple, tabele și casete marcate: *Exemplu*, *Greșeală frecventă*, *De reținut*, *Pentru afacerea ta*.
- **Aplicații:** exerciții practice. Unele se fac pe datele magazinului folosit ca exemplu, altele pe propria afacere sau pe una pe care o cunoști.
- **Întrebări de verificare**, cu răspunsuri scurte.
- **De reținut:** ideile cu care e bine să pleci.
- **Surse și lecturi recomandate.**

Capitolele pot fi citite și separat. Când un subiect este tratat pe larg în altă parte, textul te trimite acolo.

## Magazinul din exemple: Cămara de la Dunăre

Aproape toate exemplele folosesc aceeași afacere: **Cămara de la Dunăre**, un mic magazin online din Galați care vinde dulcețuri, zacuscă, miere și siropuri de la producători locali.

Magazinul este **fictiv**, iar toate cifrele lui sunt construite pentru exercițiu. Le-am păstrat aceleași de la un capăt la altul al suportului, ca să poți urmări o singură poveste:

| | Septembrie | Noiembrie | Schimbare |
|---|---|---|---|
| Vizite | 18.860 | 32.140 | +70% |
| Comenzi | 553 | 796 | +44% |
| Venit | 85.400 lei | 109.125 lei | +28% |
| Rezultat simplificat | 18.088 lei | 6.758 lei | -63% |

Comenzile cresc, venitul crește, iar rezultatul scade la aproape o treime. Întrebarea „de ce?” traversează tot suportul: capitolul 5 face investigația în cifre, capitolele 6 și 7 arată cum o pui în grafice, capitolul 8 o reface în Python, iar capitolul 9 discută ce decizie iei.

Setul de date complet (12 săptămâni, 4 canale) este descris în Anexa C și se găsește în fișierul `date/camara_saptamanal.csv`, alături de acest document.

## Legătura cu lecția interactivă

Lecția 1 a cursului există și ca prezentare interactivă (fișierul `lectia-1-interactiva/lectia-1-ebusiness.html`). Ea folosește aceeași Cămară și aceleași cifre. Dacă vrei să te joci cu datele înainte să citești, simulatorul și laboratorul din lecție corespund capitolelor 5 și 9.

Lecția 2 continuă pe aceleași date, dar în Python. În browser citești și completezi cod Python pe datele Cămării de la Dunăre și scrii patru funcții: `rezultat_lunar`, `venit_pe_canal`, `rata_conversie` și `grafic_canale`. Apoi le predai agentului Pi din terminal, care le folosește ca pe niște unelte când îi pui întrebări despre magazin. Lecția se potrivește cu capitolul 8, despre Python pentru analiza datelor.

## Despre cifre și surse

- Cifrele despre Cămara sunt fictive și marcate ca atare.
- Cifrele despre lumea reală apar doar împreună cu sursa lor. Unde nu am găsit o sursă primară, am preferat să omitem cifra.
- Trimiterile la legislație au rol de orientare. Nu țin loc de consultanță juridică sau fiscală.
