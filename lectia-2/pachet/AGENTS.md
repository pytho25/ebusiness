# Cămara de la Dunăre (Lecția 2)

Acest folder conține analiza magazinului online: funcțiile din `camara.py`, testele din `teste/` și datele din `date/camara_saptamanal.csv`.
Coloanele CSV: `saptamana`, `luna`, `canal`, `vizite`, `comenzi`, `venit`, `marja_bruta`, `cost_marketing`, `cost_ambalare_livrare`, `contributie` (marja minus costurile de marketing și de ambalare și livrare).

## Reguli

- Folosește funcțiile din `camara.py`. Nu reface aceleași calcule în alt fel. Dacă o funcție este neterminată (ridică `NotImplementedError`) și studentul îți cere s-o completezi, completeaz-o în `camara.py`, fără să modifici testele și fără să atingi funcțiile care trec deja.
- Rulează Python din `.venv`: pe Windows `.venv\Scripts\python.exe`, pe macOS `.venv/bin/python`.
- Salvează graficele în `grafice/`: PNG pentru matplotlib, HTML pentru plotly, cu biblioteca inclusă (`include_plotlyjs=True`).
- Pune `@unealta` și un docstring pe orice funcție nouă.
- Nu modifica `_lectie.py`, `teste/test_camara.py` și `date/`.
- Pune testele noi în `teste/test_student.py`.
- Rulează testele cu Python din `.venv`, fără să-l activezi: pe macOS `.venv/bin/python -m pytest teste -q`, pe Windows `.venv\Scripts\python.exe -m pytest teste -q`.
- Răspunde în română.
