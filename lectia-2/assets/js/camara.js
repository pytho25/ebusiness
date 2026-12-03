// Compune camara.py din sablon si din functiile studentului. Modul pur: primeste textul sablonului
// ca argument, nu atinge document, retea sau stare, ca sa se poata importa si in Node.

export const NUME_FUNCTII = ["rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"];

const INCEPUT = "    ";

export function scheletul(nume) {
  return `${INCEPUT}raise NotImplementedError("${nume} nu este terminată")`;
}

// Taburile de la inceputul liniei devin patru spatii; sfarsitul de linie Windows dispare.
// Fara linii goale la coada.
function linii(text) {
  const l = String(text)
    .replace(/\r\n?/g, "\n")
    .split("\n")
    .map((x) => x.replace(/^[ \t]+/, (w) => w.replaceAll("\t", INCEPUT)).replace(/[ \t]+$/, ""));
  while (l.length && l[l.length - 1] === "") l.pop();
  return l;
}

function indenteaza(text) {
  return linii(text)
    .map((x) => (x === "" ? "" : INCEPUT + x))
    .join("\n");
}

function comentariu(text) {
  const l = linii(text).map((x) => (x === "" ? `${INCEPUT}#` : `${INCEPUT}# ${x}`));
  return [`${INCEPUT}# Încercarea ta, neterminată:`, ...l].join("\n");
}

// Docstring-ul studentului, cu sau fara ghilimele in jur. Trei ghilimele in text devin trei
// apostrofuri; backslash-ul se dubleaza (un "\U" sau "\N" scris de student ar rupe fisierul);
// un text care se termina cu ghilimele primeste un spatiu la coada.
function docstring(text) {
  let t = String(text).trim();
  if (t.length >= 6 && t.startsWith('"""') && t.endsWith('"""')) t = t.slice(3, -3);
  t = t.replaceAll("\\", "\\\\").replaceAll('"""', "'''");
  if (/"$/.test(t)) t += " ";
  return indenteaza(`"""${t}"""`);
}

function inlocuieste(text, fel, nume, continut) {
  const model = new RegExp(`(^    # >>> ${fel}:${nume}\\n)([\\s\\S]*?)(^    # <<< ${fel}:${nume}$)`, "m");
  if (!model.test(text)) throw new Error(`marcaj ${fel}:${nume} negăsit`);
  return text.replace(model, (_, inceput, __, sfarsit) => inceput + continut + "\n" + sfarsit);
}

// Marcajele raman; se inlocuieste doar ce este intre ele. Functie absenta sau cu corpul gol:
// ramane scheletul. doarTrecute: functia cu trecut !== true primeste scheletul (si docstring-ul
// din sablon), iar incercarea studentului ramane in comentariu, ca fisierul sa fie mereu importabil.
export function compuneCamara(sablon, functii = {}, { doarTrecute = false } = {}) {
  let text = sablon;
  for (const nume of NUME_FUNCTII) {
    const f = functii && Object.hasOwn(functii, nume) ? functii[nume] : null;
    if (!f || typeof f.corp !== "string") continue;
    const gol = linii(f.corp).length === 0;
    if (doarTrecute && f.trecut !== true) {
      const incercare = gol ? "" : "\n" + comentariu(f.corp);
      text = inlocuieste(text, "corp", nume, scheletul(nume) + incercare);
      continue;
    }
    if (!gol) text = inlocuieste(text, "corp", nume, indenteaza(f.corp));
    if (typeof f.doc === "string" && f.doc.trim() !== "") text = inlocuieste(text, "doc", nume, docstring(f.doc));
  }
  return text;
}
