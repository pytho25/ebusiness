// Pyodide intr-un Web Worker de tip modul. Protocol: mesaje {id, tip, ...}, raspunsuri {id, ...}.
//   porneste {radacina, lectie} -> {ok} sau {ok: false, eroare}
//   ruleaza {cod}               -> {ok, stdout, valoare, eroare, imagini}
//   testeaza {camaraPy, functie} -> {ok, teste}
// Workerul nu se opreste singur: limita de timp o aplica firul principal, cu worker.terminate().

const LUCRU = "/lucru";

// [ce se cere de la radacina lectiei, unde se scrie in folderul de lucru]
const FISIERE = [
  ["date/camara_saptamanal.csv", "date/camara_saptamanal.csv"],
  ["pachet/_lectie.py", "_lectie.py"],
  ["pachet/teste/__init__.py", "teste/__init__.py"],
  ["pachet/teste/test_camara.py", "teste/test_camara.py"],
];

// Uneltele Python ale paginii. Intorc JSON, ca None sa ajunga null si sa nu ramana obiecte Python in JS.
const UNELTE = String.raw`
import ast, base64, importlib, io, json, os, sys, traceback
from contextlib import redirect_stderr, redirect_stdout

os.chdir("${LUCRU}")
if "${LUCRU}" not in sys.path:
    sys.path.insert(0, "${LUCRU}")
# camara.py se rescrie des, uneori in aceeasi secunda: fara .pyc vechi
sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas
import _lectie

# 18088.0 in loc de np.float64(18088.0), ca in exemplele din lectie
np.set_printoptions(legacy="1.25")

COD = "<cod>"


def _linia(e, fisier):
    if isinstance(e, SyntaxError) and e.filename and os.path.basename(e.filename) == fisier:
        return e.lineno
    linie = None
    for cadru in traceback.extract_tb(e.__traceback__):
        if os.path.basename(cadru.filename) == fisier:
            linie = cadru.lineno
    return linie


def _mesaj(e, fisier, unde):
    text = "".join(traceback.format_exception_only(type(e), e)).strip().splitlines()[-1]
    linie = _linia(e, fisier)
    return f"{text} ({unde} {linie})" if linie else text


def _imagini():
    imagini = []
    for nr in plt.get_fignums():
        buf = io.BytesIO()
        plt.figure(nr).savefig(buf, format="png")
        imagini.append("data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii"))
    plt.close("all")
    return imagini


def ruleaza(cod):
    iesire = io.StringIO()
    rezultat = {"ok": True, "stdout": "", "valoare": None, "eroare": None, "imagini": []}
    spatiu = {"__name__": "__main__"}
    try:
        arbore = ast.parse(cod, COD)
        ultima = None
        if arbore.body and isinstance(arbore.body[-1], ast.Expr):
            ultima = ast.Expression(arbore.body.pop().value)
        with redirect_stdout(iesire), redirect_stderr(iesire):
            exec(compile(arbore, COD, "exec"), spatiu)
            if ultima is not None:
                valoare = eval(compile(ultima, COD, "eval"), spatiu)
                if valoare is not None:
                    rezultat["valoare"] = repr(valoare)
    except BaseException as e:
        rezultat["ok"] = False
        rezultat["eroare"] = _mesaj(e, COD, "linia")
    rezultat["stdout"] = iesire.getvalue()
    rezultat["imagini"] = _imagini()
    return json.dumps(rezultat)


def testeaza(camara_py, functie):
    with open("camara.py", "w", encoding="utf-8") as f:
        f.write(camara_py)
    for nume in list(sys.modules):
        if nume in ("camara", "teste") or nume.startswith("teste."):
            del sys.modules[nume]
    importlib.invalidate_caches()
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            teste = _lectie.ruleaza_teste(functie)
    except BaseException as e:
        teste = [{
            "nume": "camara.py",
            "descriere": "Fișierul camara.py se încarcă fără erori.",
            "trecut": False,
            "mesaj": _mesaj(e, "camara.py", "camara.py, linia"),
        }]
    finally:
        plt.close("all")
    return json.dumps({"ok": bool(teste) and all(t["trecut"] for t in teste), "teste": teste})
`;

let ruleazaPy = null;
let testeazaPy = null;

// Pyodide 314 nu respinge loadPyodide cand fisierul .wasm nu se poate aduce sau porni: scrie
// "wasm instantiation failed!" cu console.warn si asteapta la nesfarsit. De aceea, cat timp
// porneste, o cerere picata din folderul distributiei sau acel avertisment opresc pornirea cu
// eroare. In acel folder sunt doar fisierele fara de care Python nu porneste (nucleul si rotile
// pentru pandas si matplotlib; lista exacta o verifica test_pyodide.py), deci orice esec acolo e
// fatal. Alte cereri nu sunt urmarite; fisierele lectiei le verifica incarca() singura.
// O incarcare care se blocheaza fara sa pice (o cerere care nu se mai termina) o opreste firul
// principal, prin limita de timp a incarcarii din python.js.
let laEsec = null;
let distributieUrmarita = null;
const fetchOriginal = self.fetch.bind(self);
self.fetch = async (resursa, optiuni) => {
  const adresa = String(resursa.url || resursa);
  const urmarita = () => laEsec && distributieUrmarita && adresa.startsWith(distributieUrmarita);
  let r;
  try {
    r = await fetchOriginal(resursa, optiuni);
  } catch (err) {
    if (urmarita()) laEsec(new Error(`${adresa}: ${err.message}`));
    throw err;
  }
  if (!r.ok && urmarita()) laEsec(new Error(`${adresa}: HTTP ${r.status}`));
  return r;
};
const avertizeazaOriginal = console.warn.bind(console);
console.warn = (...args) => {
  if (laEsec && String(args[0]).includes("wasm instantiation failed")) {
    laEsec(new Error("pyodide.asm.wasm nu a putut porni"));
  }
  avertizeazaOriginal(...args);
};

async function porneste(date) {
  if (ruleazaPy) return;
  distributieUrmarita = date.radacina;
  const esec = new Promise((_, respinge) => {
    laEsec = respinge;
  });
  try {
    await Promise.race([incarca(date), esec]);
  } finally {
    laEsec = null;
    distributieUrmarita = null;
  }
}

async function incarca({ radacina, lectie }) {
  const { loadPyodide } = await import(radacina + "pyodide.mjs");
  const pyodide = await loadPyodide({
    indexURL: radacina,
    packageBaseUrl: radacina,
    env: { MPLBACKEND: "Agg" },
    stdout: () => {},
    stderr: () => {},
  });
  const erori = [];
  await pyodide.loadPackage(["pandas", "matplotlib"], {
    messageCallback: () => {},
    errorCallback: (m) => erori.push(m),
  });
  if (erori.length) throw new Error(erori.join("\n"));
  for (const [sursa, tinta] of FISIERE) {
    const r = await fetch(lectie + sursa);
    if (!r.ok) throw new Error(`${sursa}: HTTP ${r.status}`);
    const cale = `${LUCRU}/${tinta}`;
    pyodide.FS.mkdirTree(cale.slice(0, cale.lastIndexOf("/")));
    pyodide.FS.writeFile(cale, new Uint8Array(await r.arrayBuffer()));
  }
  const spatiu = pyodide.toPy({});
  pyodide.runPython(UNELTE, { globals: spatiu });
  ruleazaPy = spatiu.get("ruleaza");
  testeazaPy = spatiu.get("testeaza");
}

self.onmessage = async (e) => {
  const { id, tip } = e.data;
  try {
    if (tip === "porneste") {
      await porneste(e.data);
      self.postMessage({ id, ok: true });
    } else if (tip === "ruleaza") {
      self.postMessage({ id, ...JSON.parse(ruleazaPy(e.data.cod)) });
    } else if (tip === "testeaza") {
      self.postMessage({ id, ...JSON.parse(testeazaPy(e.data.camaraPy, e.data.functie)) });
    } else {
      throw new Error(`mesaj necunoscut: ${tip}`);
    }
  } catch (err) {
    self.postMessage({ id, ok: false, eroare: String((err && err.message) || err) });
  }
};
