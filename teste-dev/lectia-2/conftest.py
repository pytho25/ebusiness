import contextlib
import functools
import shutil
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

PACHET = Path(__file__).resolve().parents[2] / "lectia-2" / "pachet"

if str(PACHET) not in sys.path:
    sys.path.insert(0, str(PACHET))


def _uita_module_lucru():
    """Scoate din cache modulele din folderul de lucru, ca testele sa nu se amestece."""
    for nume in list(sys.modules):
        if nume in ("camara", "teste") or nume.startswith("teste."):
            del sys.modules[nume]


PAGINA = Path(__file__).resolve().parents[2] / "lectia-2"
RADACINA = Path(__file__).resolve().parents[2]


class _Fisiere(SimpleHTTPRequestHandler):
    """Fisiere statice, cu tipurile cerute de module ES si de WebAssembly, fara jurnal."""

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".wasm": "application/wasm",
    }

    def log_message(self, format, *args):
        pass


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    # coada implicita (5) se umple cand pagina cere multe fisiere deodata: conexiuni respinse
    request_queue_size = 128

    def handle_error(self, request, client_address):
        # clientul a inchis conexiunea (worker oprit, pagina inchisa): nu e o eroare de raportat
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


@contextlib.contextmanager
def _server(director):
    """Serveste `director` pe un port liber, cu un fir pe cerere; intoarce adresa radacinii."""
    server = _Server(("127.0.0.1", 0), functools.partial(_Fisiere, directory=str(director)))
    fir = threading.Thread(target=server.serve_forever, daemon=True)
    fir.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="session")
def site():
    """Serveste lectia-2/; intoarce adresa."""
    with _server(PAGINA) as adresa:
        yield adresa


@pytest.fixture(scope="session")
def _radacina_repo():
    """Serveste radacina repository-ului (paginile de proba refera /lectia-2/assets/...)."""
    with _server(RADACINA) as adresa:
        yield adresa


@pytest.fixture(scope="session")
def pagina_exercitii(_radacina_repo):
    return _radacina_repo + "teste-dev/lectia-2/pagini/exercitii.html"


@pytest.fixture(scope="session")
def pagina_python(_radacina_repo):
    """Pagina de proba care expune window.py (Python in worker) si exercitii cu cod."""
    return _radacina_repo + "teste-dev/lectia-2/pagini/python.html"


@pytest.fixture
def folder_lucru(tmp_path, monkeypatch):
    """Copiaza pachet/ intr-un folder temporar si lucreaza acolo."""
    _uita_module_lucru()
    shutil.copytree(PACHET, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    _uita_module_lucru()


@pytest.fixture
def raport_publicare(request):
    """Linii de raport pentru publicare: apar in rezumatul din terminal, si fara -s."""
    linii = request.config.__dict__.setdefault("_raport_publicare", [])
    return linii


def pytest_terminal_summary(terminalreporter):
    linii = terminalreporter.config.__dict__.get("_raport_publicare")
    if linii:
        terminalreporter.write_sep("-", "publicare")
        for linie in linii:
            terminalreporter.write_line(linie)
