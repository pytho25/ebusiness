# Lecția 2: pachetul tău

Ai nevoie de Python 3.11 sau mai nou și de Pi (agentul de cod din terminal).

1. Deschide un terminal în folderul lecției.
2. Creează mediul `.venv`.
   - macOS: `python3 -m venv .venv`
   - Windows: `py -m venv .venv`
3. Instalează bibliotecile.
   - macOS: `.venv/bin/python -m pip install -r requirements.txt`
   - Windows: `.venv\Scripts\python.exe -m pip install -r requirements.txt`
4. `camara.py` este deja în folder. Nu-l crea din nou și nu-l suprascrie.
5. Verifică testele.
   - macOS: `.venv/bin/python -m pytest teste -q`
   - Windows: `.venv\Scripts\python.exe -m pytest teste -q`
6. Pornește Pi din acest folder: scrie `pi` în terminal. Pi citește `AGENTS.md` și lucrează după regulile de acolo.

Graficele se salvează în `grafice/`. Jurnalul apelurilor este în `jurnal.jsonl`, iar `jurnal.html` îl arată ca pagină (deschide-l cu dublu click).
