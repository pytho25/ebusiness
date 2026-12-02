# Lecția 2: pachetul tău

Ai nevoie de Python 3.11 sau mai nou și de Pi (agentul de cod din terminal).

1. Dezarhivează `pachet.zip` într-un folder și deschide un terminal în el.
2. Creează mediul `.venv`.
   - macOS: `python3 -m venv .venv`
   - Windows: `py -m venv .venv`
3. Instalează bibliotecile.
   - macOS: `.venv/bin/python -m pip install -r requirements.txt`
   - Windows: `.venv\Scripts\python.exe -m pip install -r requirements.txt`
4. Copiază `camara_sablon.py` sub numele `camara.py` și lipește în el funcțiile din lecție.
5. Verifică testele.
   - macOS: `.venv/bin/python -m pytest teste -q`
   - Windows: `.venv\Scripts\python.exe -m pytest teste -q`
6. Pornește Pi din acest folder: scrie `pi` în terminal. Pi citește `AGENTS.md` și lucrează după regulile de acolo.

Graficele se salvează în `grafice/`. Jurnalul apelurilor este în `jurnal.jsonl`.
