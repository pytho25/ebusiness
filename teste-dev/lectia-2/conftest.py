import shutil
import socket
import subprocess
import sys
import time
import urllib.request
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


@pytest.fixture(scope="session")
def site():
    """Serveste lectia-2/ cu python -m http.server pe un port liber; intoarce adresa."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(PAGINA)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    adresa = f"http://127.0.0.1:{port}/"
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(adresa, timeout=1).close()
                break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("serverul de test nu a pornit")
        yield adresa
    finally:
        proc.terminate()
        proc.wait(timeout=5)


@pytest.fixture
def folder_lucru(tmp_path, monkeypatch):
    """Copiaza pachet/ intr-un folder temporar si lucreaza acolo."""
    _uita_module_lucru()
    shutil.copytree(PACHET, tmp_path, dirs_exist_ok=True)
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    _uita_module_lucru()


RADACINA = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def pagina_exercitii():
    """Serveste radacina repository-ului (pagina de proba refera /lectia-2/assets/...); intoarce adresa paginii."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(RADACINA)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    adresa = f"http://127.0.0.1:{port}/teste-dev/lectia-2/pagini/exercitii.html"
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(adresa, timeout=1).close()
                break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("serverul de test nu a pornit")
        yield adresa
    finally:
        proc.terminate()
        proc.wait(timeout=5)
