"""Jurnal de apeluri si rulator de teste pentru Lectia 2 (doar biblioteca standard)."""

import functools
import html
import importlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

LIMITA_REZULTAT = 120
LIMITA_ARGUMENT = 60
FISIER_JURNAL = "jurnal.jsonl"
FISIER_HTML = "jurnal.html"
FOLDER_GRAFICE = "grafice"


def _scurt(valoare, limita):
    """Text scurt pentru o valoare; un DataFrame apare ca DataFrame(N rânduri)."""
    if type(valoare).__name__ == "DataFrame":
        return f"DataFrame({len(valoare)} rânduri)"
    try:
        text = repr(valoare) if not isinstance(valoare, str) else valoare
    except Exception:
        text = f"<{type(valoare).__name__}>"
    text = " ".join(text.split())
    if len(text) > limita:
        text = text[: limita - 3] + "..."
    return text


_rulez_teste = False


def _in_teste():
    """Adevărat cât rulează testele (pytest sau ruleaza_teste): jurnalul arată doar apelurile lui Pi."""
    return _rulez_teste or "PYTEST_CURRENT_TEST" in os.environ


def _scrie_jurnal(linie):
    if sys.platform == "emscripten" or _in_teste():
        return
    try:
        with open(FISIER_JURNAL, "a", encoding="utf-8") as f:
            f.write(json.dumps(linie, ensure_ascii=False) + "\n")
        _refa_html()
    except OSError:
        pass


def _citeste_jurnal():
    try:
        with open(FISIER_JURNAL, encoding="utf-8") as f:
            return [json.loads(rand) for rand in f if rand.strip()]
    except (OSError, ValueError):
        return []


def _refa_html():
    apeluri = list(reversed(_citeste_jurnal()))
    randuri = []
    for a in apeluri:
        if "eroare" in a:
            iesire = f'<td class="eroare">{html.escape(a["eroare"])}</td>'
        else:
            iesire = f'<td>{html.escape(a.get("rezultat", ""))}</td>'
        argumente = html.escape(", ".join(a.get("argumente", [])))
        randuri.append(
            f"<tr><td>{html.escape(a.get('ora', ''))}</td>"
            f"<td><code>{html.escape(a.get('functie', ''))}</code></td>"
            f"<td>{argumente}</td>{iesire}</tr>"
        )
    grafice = ""
    folder = Path(FOLDER_GRAFICE)
    if folder.is_dir():
        legaturi = [
            f'<li><a href="{html.escape(FOLDER_GRAFICE + "/" + p.name)}">{html.escape(p.name)}</a></li>'
            for p in sorted(folder.iterdir())
            if p.is_file()
        ]
        if legaturi:
            grafice = "<h2>Grafice</h2><ul>" + "".join(legaturi) + "</ul>"
    pagina = f"""<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="3">
<title>Jurnal de apeluri</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #222; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: .4rem .6rem; text-align: left; }}
th {{ background: #f3f3f3; }}
.eroare {{ color: #b00020; }}
</style>
</head>
<body>
<h1>Jurnal de apeluri</h1>
<p>Pagina se reîmprospătează singură la 3 secunde. Cele mai noi apeluri sunt sus.</p>
<table>
<tr><th>Ora</th><th>Funcția</th><th>Argumente</th><th>Rezultat</th></tr>
{"".join(randuri)}
</table>
{grafice}
</body>
</html>
"""
    with open(FISIER_HTML, "w", encoding="utf-8") as f:
        f.write(pagina)


def unealta(f):
    """Decorator: noteaza fiecare apel al functiei in jurnal.jsonl si reface jurnal.html."""

    @functools.wraps(f)
    def invelis(*args, **kwargs):
        linie = {
            "ora": datetime.now().isoformat(timespec="seconds"),
            "functie": f.__name__,
            "argumente": [_scurt(a, LIMITA_ARGUMENT) for a in args]
            + [f"{k}={_scurt(v, LIMITA_ARGUMENT)}" for k, v in kwargs.items()],
        }
        try:
            rezultat = f(*args, **kwargs)
        except Exception as e:
            linie["eroare"] = _scurt(f"{type(e).__name__}: {e}", LIMITA_REZULTAT)
            _scrie_jurnal(linie)
            raise
        linie["rezultat"] = _scurt(rezultat, LIMITA_REZULTAT)
        _scrie_jurnal(linie)
        return rezultat

    return invelis


def ruleaza_teste(functie, modul="teste.test_camara"):
    """Ruleaza functiile test_<functie>__* din modul, in ordinea din fisier."""
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)
    importlib.invalidate_caches()
    if "camara" in sys.modules:
        importlib.reload(sys.modules["camara"])
    if modul in sys.modules:
        mod = importlib.reload(sys.modules[modul])
    else:
        mod = importlib.import_module(modul)

    prefix = f"test_{functie}__"
    teste = [
        (nume, obj)
        for nume, obj in vars(mod).items()
        if nume.startswith(prefix) and callable(obj)
    ]
    teste.sort(key=lambda p: p[1].__code__.co_firstlineno)

    rezultate = []
    global _rulez_teste
    _rulez_teste = True
    try:
        _ruleaza_lista(teste, rezultate)
    finally:
        _rulez_teste = False
    return rezultate


def _ruleaza_lista(teste, rezultate):
    for nume, test in teste:
        descriere = (test.__doc__ or "").strip().splitlines()[0] if (test.__doc__ or "").strip() else ""
        trecut, mesaj = True, ""
        try:
            test()
        except AssertionError as e:
            trecut, mesaj = False, str(e) or "Aserțiune eșuată"
        except Exception as e:
            trecut, mesaj = False, f"{type(e).__name__}: {e}"
        rezultate.append(
            {"nume": nume, "descriere": descriere, "trecut": trecut, "mesaj": mesaj}
        )
