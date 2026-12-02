// Verificatoare pure pentru exercitiile fara cod. Fara DOM, importabile in Node.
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
