// Verificatoare pure pentru exercitii. Fara DOM, importabile in Node.
// Toate intorc { corect: boolean, detalii }.

function egale(a, b) {
  return a.length === b.length && a.every((x, i) => x === b[i]);
}

export function verificaAlegere(config, indice) {
  return { corect: indice === config.corect, detalii: { indice, corect: config.corect } };
}

// asezare[i] = id-ul cosului in care e cartonasul i (sau null daca nu e asezat).
export function verificaCosuri(config, asezare) {
  const detalii = [];
  config.cartonase.forEach((c, i) => {
    if (asezare[i] !== c.cos) detalii.push(i);
  });
  return { corect: detalii.length === 0, detalii };
}

// ordine = lista de indici ai liniilor, in ordinea aleasa.
export function verificaOrdine(config, ordine) {
  const corect = config.acceptate.some((a) => egale(a, ordine));
  return { corect, detalii: ordine };
}

// perechi[i] = indicele din coloana dreapta ales pentru elementul i din stanga (sau null).
export function verificaPotrivire(config, perechi) {
  const detalii = [];
  config.potriviri.forEach((dreapta, i) => {
    if (perechi[i] !== dreapta) detalii.push(i);
  });
  return { corect: detalii.length === 0, detalii };
}

export function verificaClick(config, tinta) {
  const acceptate = Array.isArray(config.corect) ? config.corect : [config.corect];
  return { corect: acceptate.includes(tinta), detalii: { tinta } };
}

function normalizeaza(text) {
  return String(text).replace(/\s+/g, "").replace(/'/g, '"');
}

// valori[i] = textul pus in golul i (sau null).
export function verificaGol(config, valori) {
  const detalii = [];
  config.goluri.forEach((gol, i) => {
    const v = valori[i];
    const ok = v != null && gol.acceptate.some((a) => normalizeaza(a) === normalizeaza(v));
    if (!ok) detalii.push(i);
  });
  return { corect: detalii.length === 0, detalii };
}

const OPERATII = {
  "*": (a, b) => a * b,
  "+": (a, b) => a + b,
  "-": (a, b) => a - b,
  "/": (a, b) => a / b,
};

// valori: { nume: numar }. Lipsurile se iau din config.glisoare[].val.
export function calculeazaGlisor(config, valori) {
  const toate = {};
  for (const g of config.glisoare) {
    toate[g.nume] = valori && valori[g.nume] != null ? Number(valori[g.nume]) : g.val;
  }
  const cod = config.cod.replace(/\{(\w+)\}/g, (m, nume) => (nume in toate ? String(toate[nume]) : m));
  const { op, argumente } = config.rezultat;
  const f = OPERATII[op];
  const nums = argumente.map((a) => toate[a]);
  const rezultat = nums.slice(1).reduce((acc, x) => f(acc, x), nums[0]);
  return { cod, rezultat };
}

// ---------- exercitii cu Python ----------

function curataIesire(text) {
  return String(text ?? "")
    .replace(/\r\n/g, "\n")
    .split("\n")
    .map((l) => l.trimEnd())
    .join("\n")
    .trim();
}

// rezultat = ce intoarce python.ruleaza(). config.asteptat (text sau lista de texte) se compara
// cu valoarea ultimei expresii, apoi cu ce a afisat codul. Fara asteptat: orice rulare reusita.
export function verificaCod(config, rezultat) {
  if (!rezultat || !rezultat.ok) return { corect: false, detalii: "eroare" };
  if (config.asteptat == null) return { corect: true, detalii: null };
  const acceptate = [].concat(config.asteptat).map(curataIesire);
  if (rezultat.valoare != null && acceptate.includes(curataIesire(rezultat.valoare))) {
    return { corect: true, detalii: "valoare" };
  }
  if (acceptate.includes(curataIesire(rezultat.stdout))) return { corect: true, detalii: "stdout" };
  return { corect: false, detalii: "diferit" };
}

// Cel putin atatea caractere (dupa taierea spatiilor) ca un docstring sa nu fie gol sau un singur cuvant.
export const DOCSTRING_MIN = 10;

// valori: { nume: text }. detalii = numele functiilor al caror docstring e gol sau prea scurt.
export function verificaDocstring(config, valori) {
  const detalii = config.functii
    .map((f) => f.nume)
    .filter((n) => String((valori && valori[n]) ?? "").trim().length < DOCSTRING_MIN);
  return { corect: detalii.length === 0, detalii };
}

// Constructorul implicit: trei liste si o linie pandas de grupare. config.liste si config.sablon
// le pot inlocui (de exemplu un filtru dupa canal si luna).
export const CONSTRUCTOR_IMPLICIT = {
  liste: [
    { nume: "grupeaza", eticheta: "Grupează după", optiuni: ["luna", "canal"] },
    { nume: "coloana", eticheta: "Coloana", optiuni: ["vizite", "comenzi", "venit", "contributie"] },
    { nume: "operatie", eticheta: "Operația", optiuni: ["sum", "mean", "max", "min"] },
  ],
  sablon: 'df.groupby("{grupeaza}")["{coloana}"].{operatie}()',
};

export function listeConstructor(config) {
  return config.liste || CONSTRUCTOR_IMPLICIT.liste;
}

// alegeri: { nume: optiune }. Ce nu e ales apare ca ___.
export function liniaConstructor(config, alegeri) {
  const sablon = config.sablon || CONSTRUCTOR_IMPLICIT.sablon;
  return sablon.replace(/\{(\w+)\}/g, (m, nume) => (alegeri && alegeri[nume] ? alegeri[nume] : "___"));
}

// detalii = numele listelor alese gresit sau nealese. Fara config.corect, ajunge sa fie alese toate.
export function verificaConstructor(config, alegeri) {
  const detalii = listeConstructor(config)
    .map((l) => l.nume)
    .filter((n) => !alegeri[n] || (config.corect && config.corect[n] !== alegeri[n]));
  return { corect: detalii.length === 0, detalii };
}
