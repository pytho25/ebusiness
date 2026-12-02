// Python in pagina: Pyodide intr-un Web Worker (python.worker.js), cu limita de timp si repornire.
// Nimic nu porneste la import; workerul se creeaza la primul porneste().
// `radacina` este folderul distributiei Pyodide; radacina lectiei (cu date/ si pachet/) este doua
// niveluri mai sus: assets/python/ -> ./

const MESAJ_TIMP = "Codul a rulat prea mult și a fost oprit. Verifică buclele.";
const MESAJ_OPRIT = "Python s-a oprit pe neașteptate. Rulează din nou.";
const MESAJ_INCARCARE = "Python nu s-a putut încărca. Încearcă din nou.";

export function creeazaPython({ radacina = "assets/python/", timpMs = 10000 } = {}) {
  const distributie = new URL(radacina, document.baseURI).href;
  const lectie = new URL("../../", distributie).href;

  let worker = null;
  let pornire = null; // promisiunea incarcarii in curs sau reusite
  let stareCurenta = "neincarcat";
  let urmatorId = 1;
  const asteptari = new Map(); // id -> {rezolva, respinge}
  const ascultatori = [];
  let coada = Promise.resolve(); // un singur apel in worker odata, ca timpul sa fie al lui

  function seteaza(s) {
    if (s === stareCurenta) return;
    stareCurenta = s;
    for (const cb of ascultatori) cb(s);
  }

  function opreste() {
    if (worker) worker.terminate();
    worker = null;
    pornire = null;
    const ramase = [...asteptari.values()];
    asteptari.clear();
    for (const a of ramase) a.respinge(new Error(MESAJ_OPRIT));
  }

  function creeazaWorker() {
    const w = new Worker(new URL("./python.worker.js", import.meta.url), { type: "module" });
    w.onmessage = (e) => {
      const { id, ...raspuns } = e.data;
      const a = asteptari.get(id);
      if (!a) return;
      asteptari.delete(id);
      a.rezolva(raspuns);
    };
    // Scriptul nu s-a incarcat sau workerul a cazut: cine astepta afla din respingere.
    w.onerror = (e) => {
      e.preventDefault();
      if (w !== worker) return;
      opreste();
      if (stareCurenta === "gata") seteaza("neincarcat");
    };
    return w;
  }

  function trimite(mesaj) {
    const id = urmatorId++;
    return new Promise((rezolva, respinge) => {
      asteptari.set(id, { rezolva, respinge });
      worker.postMessage({ id, ...mesaj });
    });
  }

  function porneste() {
    if (!pornire) {
      const w = (worker = creeazaWorker());
      seteaza("incarca");
      pornire = trimite({ tip: "porneste", radacina: distributie, lectie }).then((r) => {
        if (!r.ok) throw new Error(r.eroare);
        seteaza("gata");
      });
      pornire.catch(() => {
        if (worker && worker !== w) return; // intre timp a pornit alt worker
        opreste();
        seteaza("eroare");
      });
    }
    return pornire;
  }

  function reporneste() {
    opreste();
    seteaza("neincarcat");
    porneste().catch(() => {});
  }

  // Trimite un apel dupa cele dinainte; la depasirea timpului sau la caderea workerului,
  // promisiunea se rezolva cu esec(mesaj), iar workerul se reporneste in fundal.
  function apel(mesaj, esec) {
    const rezultat = coada.then(async () => {
      try {
        await porneste();
      } catch {
        return esec(MESAJ_INCARCARE);
      }
      return new Promise((rezolva) => {
        let incheiat = false;
        const incheie = (r) => {
          if (incheiat) return false;
          incheiat = true;
          clearTimeout(ceas);
          rezolva(r);
          return true;
        };
        const ceas = setTimeout(() => {
          if (incheie(esec(MESAJ_TIMP))) reporneste();
        }, timpMs);
        trimite(mesaj).then(incheie, () => {
          if (incheie(esec(MESAJ_OPRIT))) reporneste();
        });
      });
    });
    coada = rezultat.catch(() => {});
    return rezultat;
  }

  return {
    porneste,
    stare: () => stareCurenta,
    laSchimbare(cb) {
      ascultatori.push(cb);
    },
    ruleaza(cod) {
      return apel({ tip: "ruleaza", cod: String(cod) }, (eroare) => ({ eroare })).then((r) => ({
        ok: false,
        stdout: "",
        valoare: null,
        eroare: null,
        imagini: [],
        ...r,
      }));
    },
    testeaza(camaraPy, functie) {
      return apel({ tip: "testeaza", camaraPy: String(camaraPy), functie: String(functie) }, (eroare) => ({
        eroare,
        teste: [{ nume: "python", descriere: "", trecut: false, mesaj: eroare }],
      })).then((r) => ({ ok: false, teste: [], ...r }));
    },
  };
}
