// Exercitiile paginii. Nimic nu atinge `document` la import: totul porneste din monteazaTot().
// Fiecare exercitiu: <div class="ex" data-tip data-id><script type="application/json">config</script></div>
// Tipurile `cod`, `constructor` si `functie` ruleaza Python prin ctx.python (python.js).
import {
  verificaAlegere,
  verificaCosuri,
  verificaOrdine,
  verificaPotrivire,
  verificaClick,
  verificaGol,
  calculeazaGlisor,
  verificaCod,
  listeConstructor,
  liniaConstructor,
  verificaConstructor,
  verificaDocstring,
} from "./verifica.js";
import { compuneCamara, NUME_FUNCTII, scheletul } from "./camara.js";

const registru = new Map();

export function inregistreaza(tip, monteaza) {
  registru.set(tip, monteaza);
}

// ---------- unelte ----------

function el(tag, cls, text, attrs) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  if (attrs) for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  return e;
}

function buton(cls, text, attrs) {
  return el("button", cls, text, { type: "button", ...attrs });
}

function feedback(corp) {
  const p = el("p", "ex-fb", "", { "aria-live": "polite" });
  corp.append(p);
  return (text, stare) => {
    p.textContent = text;
    p.className = "ex-fb" + (stare ? " " + stare : "");
  };
}

function butonVerifica(corp, la) {
  const b = buton("btn ex-verifica", "Verifică");
  b.addEventListener("click", la);
  corp.append(b);
  return b;
}

function codBloc(text, cls = "ex-cod") {
  return el("pre", cls, text);
}

// Gest comun: alegi o piesa, apoi apesi tinta (click, tactil, tastatura), sau o tragi (HTML5 drag).
// la(sursaEl, tintaEl) intoarce, optional, un selector de refocalizat dupa redesenare.
function alegeSiAsaza(corp, { sursa, tinta, la, faraSelectie, blocat }) {
  let sel = null;
  const marcheaza = () => {
    corp.querySelectorAll(sursa).forEach((s) => s.setAttribute("aria-pressed", String(s === sel)));
  };
  const asaza = (s, t) => {
    const focus = la(s, t);
    sel = null;
    marcheaza();
    if (focus) corp.querySelector(focus)?.focus();
  };
  corp.addEventListener("click", (e) => {
    if (blocat()) return;
    const t = e.target.closest(tinta);
    const s = e.target.closest(sursa);
    if (sel && !corp.contains(sel)) sel = null;
    if (sel && t && t !== sel) return asaza(sel, t);
    if (s) {
      sel = sel === s ? null : s;
      return marcheaza();
    }
    if (!sel && t && faraSelectie) faraSelectie(t);
  });
  // Tastatura pe tinte care nu sunt butoane (ex. cosurile): Enter sau Space.
  corp.addEventListener("keydown", (e) => {
    if ((e.key === "Enter" || e.key === " ") && e.target.matches(tinta) && !e.target.matches("button")) {
      e.preventDefault();
      e.target.click();
    }
  });
  let tras = null;
  corp.addEventListener("dragstart", (e) => {
    const s = e.target.closest?.(sursa);
    if (!s || blocat()) return;
    tras = s;
    if (e.dataTransfer) {
      e.dataTransfer.setData("text/plain", "ex");
      e.dataTransfer.effectAllowed = "move";
    }
  });
  corp.addEventListener("dragover", (e) => {
    if (tras && e.target.closest(tinta)) e.preventDefault();
  });
  corp.addEventListener("drop", (e) => {
    const t = e.target.closest(tinta);
    if (!tras || !t) return;
    e.preventDefault();
    const s = tras;
    tras = null;
    if (s !== t) asaza(s, t);
  });
  corp.addEventListener("dragend", () => {
    tras = null;
  });
}

// ---------- alegere ----------

function monteazaAlegere(corp, config, ctx) {
  if (config.intrebare) corp.append(el("p", "ex-intrebare", config.intrebare));
  if (config.cod) corp.append(codBloc(config.cod));
  const lista = el("div", "opts");
  const butoane = config.variante.map((v, i) => {
    const b = buton("opt", null, { "data-i": String(i), "aria-pressed": "false" });
    b.append(el("span", "opt-k", "ABCDEF"[i]), el("span", "opt-t", v));
    lista.append(b);
    return b;
  });
  corp.append(lista);
  const rez = el("p", "ex-rez", config.rezultat != null ? "Rezultat: " + config.rezultat : "");
  rez.hidden = true;
  if (config.predictie) corp.append(rez);
  const fb = feedback(corp);
  function alege(i) {
    const r = verificaAlegere(config, i);
    butoane.forEach((b, j) => {
      b.setAttribute("aria-pressed", String(j === i));
      b.classList.toggle("ok", r.corect && j === i);
      b.classList.toggle("bad", !r.corect && j === i);
    });
    if (config.predictie) rez.hidden = false;
    if (r.corect) {
      fb("Corect. " + (config.explicatie || ""), "ok");
      ctx.rezolva();
    } else {
      fb(config.feedback?.[i] || "Nu chiar. Mai gândește-te și încearcă altă variantă.", "bad");
    }
  }
  lista.addEventListener("click", (e) => {
    const b = e.target.closest(".opt");
    if (b && !ctx.rezolvat()) alege(+b.dataset.i);
  });
  if (ctx.deja) {
    butoane[config.corect].classList.add("ok");
    butoane[config.corect].setAttribute("aria-pressed", "true");
    if (config.predictie) rez.hidden = false;
    fb("Corect. " + (config.explicatie || ""), "ok");
  }
}

// ---------- cosuri ----------

function monteazaCosuri(corp, config, ctx) {
  let asezare = config.cartonase.map(() => null);
  if (ctx.deja) asezare = config.cartonase.map((c) => c.cos);
  let gresite = new Set();
  const zona = el("div", "cosuri");
  corp.append(zona);
  const fb = feedback(corp);
  const verifica = butonVerifica(corp, () => {
    const r = verificaCosuri(config, asezare);
    gresite = new Set(r.detalii);
    if (r.corect) {
      fb("Corect. Toate cartonașele sunt la locul lor.", "ok");
      ctx.rezolva();
    } else {
      const n = r.detalii.length;
      fb(n === 1 ? "Un cartonaș nu e la locul lui." : `${n} cartonașe nu sunt la locul lor.`, "bad");
    }
    deseneaza();
  });
  function carton(k) {
    const c = buton("carton" + (gresite.has(k) ? " ex-gresit" : ""), config.cartonase[k].text, {
      "data-k": String(k),
      "aria-pressed": "false",
      draggable: "true",
    });
    return c;
  }
  function deseneaza() {
    zona.textContent = "";
    const pool = el("div", "cos cos-pool", null, { "data-cos": "_pool", tabindex: "0", role: "group", "aria-label": "Cartonașe de așezat" });
    asezare.forEach((a, k) => a === null && pool.append(carton(k)));
    zona.append(pool);
    const cosuri = el("div", "cosuri-lista");
    for (const c of config.cosuri) {
      const b = el("div", "cos", null, { "data-cos": c.id, tabindex: "0", role: "group", "aria-label": "Coș " + c.nume });
      b.append(el("h4", "cos-nume", c.nume));
      asezare.forEach((a, k) => a === c.id && b.append(carton(k)));
      cosuri.append(b);
    }
    zona.append(cosuri);
    verifica.disabled = ctx.rezolvat();
  }
  alegeSiAsaza(zona, {
    sursa: ".carton",
    tinta: ".cos",
    blocat: () => ctx.rezolvat(),
    la(s, t) {
      const k = +s.dataset.k;
      asezare[k] = t.dataset.cos === "_pool" ? null : t.dataset.cos;
      gresite.delete(k);
      deseneaza();
      return `.carton[data-k="${k}"]`;
    },
  });
  deseneaza();
  if (ctx.deja) fb("Corect. Toate cartonașele sunt la locul lor.", "ok");
}

// ---------- ordine ----------

function monteazaOrdine(corp, config, ctx) {
  let ordine = ctx.deja ? [...config.acceptate[0]] : config.initial ? [...config.initial] : config.linii.map((_, i) => i).reverse();
  const lista = el("div", "linii");
  corp.append(lista);
  const fb = feedback(corp);
  const verifica = butonVerifica(corp, () => {
    const r = verificaOrdine(config, ordine);
    if (r.corect) {
      fb("Corect. Ordinea merge.", "ok");
      ctx.rezolva();
      deseneaza();
    } else {
      fb("Ordinea nu e bună încă. Gândește-te ce linie trebuie să existe înaintea celorlalte.", "bad");
    }
  });
  function deseneaza() {
    lista.textContent = "";
    ordine.forEach((idx, pos) => {
      lista.append(buton("linie", config.linii[idx], { "data-k": String(pos), "aria-pressed": "false", draggable: "true" }));
    });
    verifica.disabled = ctx.rezolvat();
  }
  function schimba(a, b) {
    [ordine[a], ordine[b]] = [ordine[b], ordine[a]];
    deseneaza();
    return `.linie[data-k="${b}"]`;
  }
  alegeSiAsaza(lista, {
    sursa: ".linie",
    tinta: ".linie",
    blocat: () => ctx.rezolvat(),
    la: (s, t) => schimba(+s.dataset.k, +t.dataset.k),
  });
  lista.addEventListener("keydown", (e) => {
    const l = e.target.closest(".linie");
    if (!l || ctx.rezolvat() || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
    const a = +l.dataset.k;
    const b = e.key === "ArrowUp" ? a - 1 : a + 1;
    if (b < 0 || b >= ordine.length) return;
    e.preventDefault();
    lista.querySelector(schimba(a, b))?.focus();
  });
  deseneaza();
  if (ctx.deja) fb("Corect. Ordinea merge.", "ok");
}

// ---------- potrivire ----------

function monteazaPotrivire(corp, config, ctx) {
  let perechi = ctx.deja ? [...config.potriviri] : config.stanga.map(() => null);
  let selStanga = null;
  let gresite = new Set();
  const zona = el("div", "potrivire");
  corp.append(zona);
  const fb = feedback(corp);
  const verifica = butonVerifica(corp, () => {
    const r = verificaPotrivire(config, perechi);
    gresite = new Set(r.detalii);
    if (r.corect) {
      fb("Corect. Toate perechile se potrivesc.", "ok");
      ctx.rezolva();
    } else {
      fb(
        r.detalii.length === 1 ? "O pereche nu se potrivește." : `${r.detalii.length} perechi nu se potrivesc.`,
        "bad"
      );
    }
    deseneaza();
  });
  function deseneaza() {
    zona.textContent = "";
    const st = el("div", "p-col");
    const dr = el("div", "p-col");
    config.stanga.forEach((t, i) => {
      const legat = perechi[i] !== null;
      const b = buton(
        "p-stanga" + (gresite.has(i) ? " ex-gresit" : ""),
        (legat ? `${i + 1}. ` : "") + t,
        { "data-i": String(i), "aria-pressed": String(selStanga === i) }
      );
      st.append(b);
    });
    config.dreapta.forEach((t, j) => {
      const nr = perechi.map((p, i) => (p === j ? i + 1 : null)).filter(Boolean);
      dr.append(
        buton("p-dreapta" + (nr.length ? " legat" : ""), (nr.length ? `${nr.join(",")}. ` : "") + t, {
          "data-i": String(j),
        })
      );
    });
    zona.append(st, dr);
    verifica.disabled = ctx.rezolvat();
  }
  zona.addEventListener("click", (e) => {
    if (ctx.rezolvat()) return;
    const s = e.target.closest(".p-stanga");
    const d = e.target.closest(".p-dreapta");
    if (s) {
      const i = +s.dataset.i;
      selStanga = selStanga === i ? null : i;
      gresite.delete(i);
    } else if (d && selStanga !== null) {
      const j = +d.dataset.i;
      perechi = perechi.map((p) => (p === j ? null : p));
      perechi[selStanga] = j;
      gresite.delete(selStanga);
      selStanga = null;
      fb("");
    } else if (d) {
      fb("Alege mai întâi un element din coloana din stânga.", "");
    }
    deseneaza();
    const apasat = s || d;
    if (apasat) {
      const cls = s ? ".p-stanga" : ".p-dreapta";
      zona.querySelector(`${cls}[data-i="${apasat.dataset.i}"]`)?.focus();
    }
  });
  deseneaza();
  if (ctx.deja) fb("Corect. Toate perechile se potrivesc.", "ok");
}

// ---------- click ----------

function monteazaClick(corp, config, ctx) {
  const zona = el("div", "click-zona stil-" + (config.stil || "lista"));
  const tinte = [];
  if (config.stil === "tabel") {
    const t = el("table", "ex-tabel");
    const cap = el("tr");
    config.antet.forEach((h, j) => {
      const th = el("th");
      th.append(buton("celula", h, { "data-tinta": `col${j}` }));
      cap.append(th);
    });
    const thead = el("thead");
    thead.append(cap);
    t.append(thead);
    const tb = el("tbody");
    config.randuri.forEach((rand, i) => {
      const tr = el("tr");
      rand.forEach((v, j) => {
        const td = el("td");
        td.append(buton("celula", String(v), { "data-tinta": `r${i}c${j}` }));
        tr.append(td);
      });
      tb.append(tr);
    });
    t.append(tb);
    zona.append(t);
  } else {
    const cod = config.stil === "cod";
    const cont = cod ? el("div", "ex-cod linii-cod") : el("div", "chips");
    for (const x of config.elemente) {
      cont.append(buton(cod ? "linie-cod" : "chip", x.text, { "data-tinta": x.tinta }));
    }
    zona.append(cont);
  }
  corp.append(zona);
  const fb = feedback(corp);
  zona.addEventListener("click", (e) => {
    const b = e.target.closest("[data-tinta]");
    if (!b || ctx.rezolvat()) return;
    const r = verificaClick(config, b.dataset.tinta);
    zona.querySelectorAll(".ex-gresit").forEach((x) => x.classList.remove("ex-gresit"));
    if (r.corect) {
      b.classList.add("ok");
      fb("Corect. Asta era.", "ok");
      ctx.rezolva();
    } else {
      b.classList.add("ex-gresit");
      fb(config.feedback || "Nu acesta. Mai caută o dată.", "bad");
    }
  });
  if (ctx.deja) {
    const acc = Array.isArray(config.corect) ? config.corect[0] : config.corect;
    zona.querySelector(`[data-tinta="${acc}"]`)?.classList.add("ok");
    fb("Corect. Asta era.", "ok");
  }
}

// ---------- gol ----------

function monteazaGol(corp, config, ctx) {
  const valori = ctx.deja ? config.goluri.map((g) => g.acceptate[0]) : config.goluri.map(() => null);
  let gresite = new Set();
  const cod = codBloc("");
  const piese = el("div", "piese");
  corp.append(cod, piese);
  const fb = feedback(corp);
  const verifica = butonVerifica(corp, () => {
    const r = verificaGol(config, valori);
    gresite = new Set(r.detalii);
    if (r.corect) {
      fb("Corect. Codul se completează bine.", "ok");
      ctx.rezolva();
    } else {
      fb(r.detalii.length === 1 ? "Un gol nu e completat bine." : `${r.detalii.length} goluri nu sunt completate bine.`, "bad");
    }
    deseneaza();
  });
  piese.append(...config.piese.map((p, k) => buton("piesa", p, { "data-k": String(k), "aria-pressed": "false", draggable: "true" })));
  const bucati = config.cod.split("___");
  function deseneaza() {
    cod.textContent = "";
    bucati.forEach((b, i) => {
      cod.append(document.createTextNode(b));
      if (i < bucati.length - 1) {
        const g = buton(
          "gol" + (gresite.has(i) ? " ex-gresit" : "") + (valori[i] != null ? " plin" : ""),
          valori[i] != null ? valori[i] : "     ",
          { "data-i": String(i), "aria-label": `Gol ${i + 1}` }
        );
        cod.append(g);
      }
    });
    verifica.disabled = ctx.rezolvat();
  }
  alegeSiAsaza(corp, {
    sursa: ".piesa",
    tinta: ".gol",
    blocat: () => ctx.rezolvat(),
    la(s, t) {
      const i = +t.dataset.i;
      valori[i] = config.piese[+s.dataset.k];
      gresite.delete(i);
      deseneaza();
      return `.gol[data-i="${i}"]`;
    },
    faraSelectie(t) {
      const i = +t.dataset.i;
      if (valori[i] != null) {
        valori[i] = null;
        deseneaza();
        corp.querySelector(`.gol[data-i="${i}"]`)?.focus();
      }
    },
  });
  deseneaza();
  if (ctx.deja) fb("Corect. Codul se completează bine.", "ok");
}

// ---------- glisor ----------

function formateaza(n) {
  return String(Number(n.toFixed(2)));
}

function monteazaGlisor(corp, config, ctx) {
  const valori = {};
  const comenzi = el("div", "glisoare");
  const cod = codBloc("");
  const rez = el("p", "ex-rez-val");
  const afiseaza = () => {
    const r = calculeazaGlisor(config, valori);
    cod.textContent = r.cod;
    rez.textContent = `${config.rezultat.eticheta} = ${formateaza(r.rezultat)}`;
  };
  for (const g of config.glisoare) {
    valori[g.nume] = g.val;
    const rand = el("label", "glisor");
    const iesire = el("output", "glisor-val", String(g.val));
    const inp = el("input", null, null, {
      type: "range",
      min: g.min,
      max: g.max,
      step: g.pas,
      value: g.val,
      "data-nume": g.nume,
    });
    inp.addEventListener("input", () => {
      valori[g.nume] = Number(inp.value);
      iesire.textContent = inp.value;
      afiseaza();
      ctx.rezolva();
    });
    rand.append(el("span", "glisor-nume", g.nume), inp, iesire);
    comenzi.append(rand);
  }
  corp.append(comenzi, cod, rez);
  afiseaza();
}

// ---------- pas ----------

function monteazaPas(corp, config, ctx) {
  if (!Array.isArray(config.urma) || config.urma.length === 0) throw new Error("pas: urma goala");
  const ultim = config.urma.length - 1;
  let i = ctx.deja ? ultim : 0;
  const cod = el("div", "ex-cod linii-cod");
  const vars = el("div", "ex-vars");
  const iesire = el("p", "ex-iesire");
  const bara = el("div", "row");
  const inapoi = buton("btn ghost ex-inapoi", "Înapoi");
  const urmator = buton("btn ex-urmator", "Următorul");
  const nr = el("span", "small");
  bara.append(inapoi, urmator, nr);
  corp.append(cod, vars, iesire, bara);
  function deseneaza(dinClick = false) {
    const pas = config.urma[i];
    cod.textContent = "";
    config.cod.forEach((l, j) => cod.append(el("div", "linie-cod" + (j === pas.linie ? " activa" : ""), l)));
    vars.textContent = "";
    const t = el("table", "ex-tabel");
    for (const [n, v] of Object.entries(pas.variabile)) {
      const tr = el("tr");
      tr.append(el("th", null, n), el("td", "num", String(v)));
      t.append(tr);
    }
    vars.append(t);
    iesire.textContent = pas.iesire ? "Afișat: " + pas.iesire : "";
    nr.textContent = `Pasul ${i + 1} din ${ultim + 1}`;
    inapoi.disabled = i === 0;
    // cu un singur pas, butonul ramane activ: apasarea lui rezolva exercitiul
    urmator.disabled = i === ultim && ultim > 0;
    if (i === ultim && dinClick) ctx.rezolva();
  }
  inapoi.addEventListener("click", () => {
    i = Math.max(0, i - 1);
    deseneaza(true);
  });
  urmator.addEventListener("click", () => {
    i = Math.min(ultim, i + 1);
    deseneaza(true);
  });
  deseneaza();
}

// ---------- copiere ----------

function monteazaCopiere(corp, config, ctx) {
  const pre = codBloc(config.text, "ex-cod");
  const rand = el("div", "row");
  const copiaza = buton("btn ghost ex-copiaza", "Copiază");
  const eticheta = el("label", "ex-bifa");
  const bifa = el("input", null, null, { type: "checkbox" });
  eticheta.append(bifa, el("span", null, "Am făcut"));
  rand.append(copiaza, eticheta);
  const fb = feedback(corp);
  corp.append(pre, rand);
  corp.append(corp.querySelector(".ex-fb"));
  copiaza.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(config.text);
      fb("Copiat.", "ok");
    } catch {
      // clipboard blocat (http, iframe): selectam textul, ca sa-l copieze cu Ctrl+C
      try {
        const r = document.createRange();
        r.selectNodeContents(pre);
        const s = getSelection();
        s.removeAllRanges();
        s.addRange(r);
        fb("Textul e selectat. Apasă Ctrl+C (sau Cmd+C).", "");
      } catch {
        fb("Selectează textul și copiază-l cu mâna.", "");
      }
    }
  });
  bifa.addEventListener("change", () => {
    if (bifa.checked) ctx.rezolva();
  });
  if (ctx.deja) bifa.checked = true;
}

// ---------- Python: rulare, stare, rezultat ----------

const STARE_PYTHON = {
  neincarcat: { text: "Python nu este pornit încă.", buton: "Pornește Python" },
  incarca: { text: "Python se încarcă. Prima dată durează câteva secunde." },
  eroare: { text: "Python nu s-a putut încărca.", buton: "Încearcă din nou" },
  lipsa: { text: "Python nu este disponibil în această pagină." },
};

// Randul cu butonul „Rulează”; cat timp Python nu e gata, in locul lui apare starea (si, unde se
// poate, un buton de pornire sau de reincercare). la() este async si se cheama doar cand Python e gata.
function zonaRulare(python, la, eticheta = "Rulează") {
  const rand = el("div", "row ex-py");
  const ruleaza = buton("btn ex-ruleaza", eticheta);
  const mesaj = el("span", "ex-py-stare", "", { "aria-live": "polite" });
  const actiune = buton("btn ghost ex-py-actiune", "");
  rand.append(ruleaza, mesaj, actiune);
  let ocupat = false;
  let esec = ""; // mesajul ultimei rulari care a aruncat
  function deseneaza() {
    const s = python ? python.stare() : "lipsa";
    const info = STARE_PYTHON[s];
    ruleaza.hidden = s !== "gata";
    ruleaza.disabled = ocupat;
    mesaj.hidden = !info && !esec;
    mesaj.textContent = (s === "eroare" && python.mesajEroare()) || (info ? info.text : "") || esec;
    actiune.hidden = !(info && info.buton);
    actiune.textContent = (info && info.buton) || "";
  }
  actiune.addEventListener("click", () => python.porneste().catch(() => {}));
  ruleaza.addEventListener("click", async () => {
    if (ocupat) return;
    ocupat = true;
    esec = "";
    deseneaza();
    try {
      await la();
    } catch (err) {
      console.error("Rularea a esuat:", err);
      esec = "Ceva nu a mers la rulare. Încearcă din nou.";
    } finally {
      ocupat = false;
      deseneaza();
    }
  });
  if (python) python.laSchimbare(deseneaza);
  deseneaza();
  return rand;
}

// Locurile pentru ce a afisat codul, valoarea ultimei linii, eroare si grafice.
function zonaRezultat(corp) {
  const stdout = el("pre", "ex-cod ex-stdout");
  const valoare = el("pre", "ex-cod ex-valoare");
  const eroare = el("p", "ex-py-eroare");
  const imagini = el("div", "ex-imagini");
  corp.append(stdout, valoare, eroare, imagini);
  function arata(r) {
    stdout.textContent = r && r.stdout ? r.stdout.replace(/\n$/, "") : "";
    valoare.textContent = r && r.valoare != null ? r.valoare : "";
    eroare.textContent = (r && r.eroare) || "";
    stdout.hidden = !stdout.textContent;
    valoare.hidden = !valoare.textContent;
    eroare.hidden = !eroare.textContent;
    imagini.textContent = "";
    for (const src of (r && r.imagini) || []) {
      imagini.append(el("img", null, null, { src, alt: "Graficul desenat de cod" }));
    }
  }
  arata(null);
  return arata;
}

// ---------- cod ----------

function monteazaCod(corp, config, ctx) {
  if (config.enunt) corp.append(el("p", "ex-intrebare", config.enunt));
  const text = config.cod || "";
  const editor = el("textarea", "ex-editor", null, {
    spellcheck: "false",
    autocapitalize: "off",
    autocomplete: "off",
    rows: String(Math.max(3, text.split("\n").length + 1)),
    "aria-label": "Codul tău",
  });
  editor.value = text;
  const corect = () => fb("Corect. " + (config.explicatie || ""), "ok");
  const rand = zonaRulare(ctx.python, async () => {
    const r = await ctx.python.ruleaza(editor.value);
    arata(r);
    const v = verificaCod(config, r);
    if (v.corect) {
      corect();
      ctx.rezolva();
    } else if (v.detalii === "eroare") {
      fb("Codul s-a oprit cu o eroare. Citește mesajul de mai sus și încearcă din nou.", "bad");
    } else {
      fb("Codul a rulat, dar rezultatul nu este cel așteptat.", "bad");
    }
  });
  corp.append(editor, rand);
  const arata = zonaRezultat(corp);
  const fb = feedback(corp);
  if (ctx.deja) corect();
}

// ---------- constructor ----------

const PREGATIRE_CONSTRUCTOR = 'import pandas as pd\ndf = pd.read_csv("date/camara_saptamanal.csv")';

function monteazaConstructor(corp, config, ctx) {
  if (config.enunt) corp.append(el("p", "ex-intrebare", config.enunt));
  const liste = listeConstructor(config);
  const alegeri = ctx.deja && config.corect ? { ...config.corect } : {};
  const comenzi = el("div", "ex-liste");
  const linie = el("pre", "ex-cod ex-linie");
  const scrieLinia = () => {
    linie.textContent = liniaConstructor(config, alegeri);
  };
  for (const l of liste) {
    const eticheta = el("label", "ex-lista");
    const lista = el("select", null, null, { "data-nume": l.nume });
    lista.append(el("option", null, "alege", { value: "" }));
    for (const o of l.optiuni) lista.append(el("option", null, o, { value: o }));
    lista.value = alegeri[l.nume] || "";
    lista.addEventListener("change", () => {
      if (lista.value) alegeri[l.nume] = lista.value;
      else delete alegeri[l.nume];
      scrieLinia();
    });
    eticheta.append(el("span", "label", l.eticheta), lista);
    comenzi.append(eticheta);
  }
  scrieLinia();
  const corect = () => fb("Corect. " + (config.explicatie || ""), "ok");
  const rand = zonaRulare(ctx.python, async () => {
    if (liste.some((l) => !alegeri[l.nume])) {
      fb("Alege câte o valoare din fiecare listă.", "");
      return;
    }
    const v = verificaConstructor(config, alegeri);
    const r = await ctx.python.ruleaza((config.pregatire ?? PREGATIRE_CONSTRUCTOR) + "\n" + linie.textContent);
    arata(r);
    if (!r.ok) {
      fb("Calculul s-a oprit cu o eroare. Schimbă o alegere și rulează din nou.", "bad");
    } else if (v.corect) {
      corect();
      ctx.rezolva();
    } else {
      fb("Tabelul a ieșit, dar nu răspunde încă la întrebare. Schimbă o alegere și rulează din nou.", "bad");
    }
  });
  corp.append(comenzi, linie, rand);
  const arata = zonaRezultat(corp);
  const fb = feedback(corp);
  if (ctx.deja) corect();
}

// ---------- functie ----------

const SABLON_URL = new URL("../../pachet/camara_sablon.py", import.meta.url).href;
let sablonPromis = null;

// Sablonul camara.py, adus o singura data; la esec urmatoarea rulare incearca din nou.
function aduSablon() {
  if (!sablonPromis) {
    sablonPromis = fetch(SABLON_URL).then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.text();
    });
    sablonPromis.catch(() => {
      sablonPromis = null;
    });
  }
  return sablonPromis;
}

const COD_GRAFIC = 'import camara\ncamara.grafic_canale(camara.incarca(), "noiembrie")';

function monteazaFunctie(corp, config, ctx) {
  const nume = config.functie;
  if (!NUME_FUNCTII.includes(nume)) throw new Error(`functie: nume necunoscut ${nume}`);
  const indicii = config.indicii;
  if (!Array.isArray(indicii) || indicii.length !== 3 || indicii.some((i) => typeof i !== "string")) {
    throw new Error("functie: indicii trebuie sa fie trei texte");
  }
  const citeste = () => ctx.stare?.ia("functii", {}) || {};
  const salvat = citeste()[nume];
  const schelet = scheletul(nume).trim();
  // punctul de plecare al editorului: corpul dat in config.start (parte din functie deja scrisa), altfel scheletul
  const start = typeof config.start === "string" && config.start.trim() !== "" ? config.start : schelet;
  if (config.enunt) corp.append(el("p", "ex-intrebare", config.enunt));
  // docstring-ul aratat: cel scris de student (din stare), altfel cel din config
  const docul = () => {
    const d = citeste()[nume]?.doc;
    return typeof d === "string" && d.trim() !== "" ? d.trim() : config.doc || "";
  };
  const semnatura = codBloc("", "ex-cod ex-semnatura");
  const deseneazaSemnatura = () => {
    const d = docul();
    semnatura.textContent = `${config.semnatura || `def ${nume}(...):`}${d ? `\n    """${d.replace(/\n/g, "\n    ")}"""` : ""}`;
  };
  deseneazaSemnatura();
  corp.append(semnatura);
  ctx.stare?.laSchimbare((cheie) => {
    if (cheie === "functii" || cheie === null) deseneazaSemnatura();
  });
  const editor = el("textarea", "ex-editor", null, {
    spellcheck: "false",
    autocapitalize: "off",
    autocomplete: "off",
    rows: "8",
    "aria-label": `Corpul funcției ${nume}`,
  });
  editor.value = salvat && typeof salvat.corp === "string" ? salvat.corp : start;

  // docstring-ul din stare ramane neatins: il scrie studentul in exercitiul de docstring
  const salveaza = (trecut) => {
    if (!ctx.stare) return;
    const fiecare = citeste();
    const vechi = fiecare[nume] || {};
    ctx.stare.pune("functii", {
      ...fiecare,
      [nume]: { corp: editor.value, doc: vechi.doc ?? "", trecut: trecut ?? vechi.trecut === true },
    });
  };
  // orice modificare nerulata este necontrolata: trecut devine false, ca camara.py sa ramana importabil
  editor.addEventListener("change", () => salveaza(false));

  const teste = el("ul", "ex-teste");
  const mesaj = el("p", "ex-py-eroare ex-mesaj-test");
  mesaj.hidden = true;
  const corect = () => fb("Corect. " + (config.explicatie || "Toate testele au trecut."), "ok");
  let arata;

  const rand = zonaRulare(
    ctx.python,
    async () => {
      // corpul care se testeaza; daca studentul il schimba cat ruleaza, rezultatul nu mai e al textului din editor
      const corpRulat = editor.value;
      let sablon;
      try {
        sablon = await aduSablon();
      } catch {
        fb("Nu am putut citi șablonul camara.py. Încearcă din nou.", "bad");
        return;
      }
      const fiecare = citeste();
      const functii = { ...fiecare, [nume]: { ...fiecare[nume], corp: corpRulat, trecut: true } };
      const r = await ctx.python.testeaza(compuneCamara(sablon, functii, { doarTrecute: true }), nume);
      teste.textContent = "";
      for (const t of r.teste) {
        const li = el("li", "ex-test " + (t.trecut ? "ok" : "bad"));
        li.append(el("span", "ex-test-stare", t.trecut ? "Trecut" : "Picat"), " ", el("span", "ex-test-descriere", t.descriere || t.nume));
        teste.append(li);
      }
      const picat = r.teste.find((t) => !t.trecut);
      mesaj.textContent = picat ? picat.mesaj : "";
      mesaj.hidden = !picat;
      salveaza(r.ok && editor.value === corpRulat);
      arata(null);
      if (r.ok) {
        corect();
        ctx.rezolva();
      } else {
        const bune = r.teste.filter((t) => t.trecut).length;
        fb(`Trec ${bune} din ${r.teste.length} teste. Citește mesajul de mai sus.`, "bad");
      }
      if (nume === "grafic_canale" && r.teste.length) {
        try {
          const g = await ctx.python.ruleaza(COD_GRAFIC);
          if (g.ok && g.imagini.length) arata({ imagini: g.imagini });
        } catch {
          // fara imagine
        }
      }
    },
    "Rulează testele",
  );
  const readu = buton("btn ghost ex-readu", "Readu scheletul");
  readu.addEventListener("click", () => {
    editor.value = start;
    salveaza(false);
  });
  rand.append(readu);

  // indicii in trei trepte; cate au fost aratate se pastreaza in stare, sub id-ul exercitiului
  const aratate = Math.min(3, Math.max(0, Number(ctx.stare?.ia("indicii", {})?.[ctx.id]) || 0));
  let nr = aratate;
  const lista = el("ol", "ex-indicii");
  const indiciu = buton("btn ghost ex-indiciu", "");
  const deseneazaIndicii = () => {
    lista.textContent = "";
    indicii.slice(0, nr).forEach((t) => lista.append(el("li", null, t)));
    lista.hidden = nr === 0;
    indiciu.textContent = nr === 0 ? "Arată un indiciu" : "Arată următorul indiciu";
    indiciu.hidden = nr >= 3;
  };
  indiciu.addEventListener("click", () => {
    nr = Math.min(3, nr + 1);
    ctx.stare?.pune("indicii", { ...(ctx.stare.ia("indicii", {}) || {}), [ctx.id]: nr });
    deseneazaIndicii();
  });
  rand.append(indiciu);

  corp.append(editor, rand, teste, mesaj);
  arata = zonaRezultat(corp);
  corp.append(lista);
  const fb = feedback(corp);
  deseneazaIndicii();
  if (ctx.deja) corect();
}

// ---------- docstring ----------

// Cate un camp de text pentru fiecare functie; textul valid ajunge in functii[nume].doc
// (de acolo il iau compuneCamara si editoarele de functii). Un docstring gol nu se accepta.
function monteazaDocstring(corp, config, ctx) {
  if (!Array.isArray(config.functii) || config.functii.length === 0 || config.functii.some((f) => !NUME_FUNCTII.includes(f?.nume))) {
    throw new Error("docstring: lista de functii lipseste sau are nume necunoscute");
  }
  const citeste = () => ctx.stare?.ia("functii", {}) || {};
  if (config.enunt) corp.append(el("p", "ex-intrebare", config.enunt));
  const campuri = {};
  for (const f of config.functii) {
    const rand = el("label", "ex-doc");
    rand.append(el("span", "label", f.semnatura || `def ${f.nume}(...):`));
    const camp = el("textarea", "ex-editor ex-doc-camp", null, {
      rows: "2",
      spellcheck: "false",
      "data-nume": f.nume,
      "aria-label": `Docstring-ul funcției ${f.nume}`,
    });
    if (f.indiciu) camp.setAttribute("placeholder", f.indiciu);
    const salvat = citeste()[f.nume]?.doc;
    camp.value = typeof salvat === "string" ? salvat : "";
    camp.addEventListener("input", () => camp.removeAttribute("aria-invalid"));
    campuri[f.nume] = camp;
    rand.append(camp);
    corp.append(rand);
  }
  const valori = () => Object.fromEntries(Object.entries(campuri).map(([n, c]) => [n, c.value]));
  const salveaza = () => {
    if (!ctx.stare) return;
    const fiecare = citeste();
    const nou = { ...fiecare };
    for (const [n, c] of Object.entries(campuri)) nou[n] = { ...fiecare[n], doc: c.value.trim() };
    ctx.stare.pune("functii", nou);
  };
  const corect = () => fb("Corect. Docstring-urile sunt salvate și apar în funcțiile tale.", "ok");
  butonVerifica(corp, () => {
    const r = verificaDocstring(config, valori());
    for (const [n, c] of Object.entries(campuri)) {
      if (r.detalii.includes(n)) c.setAttribute("aria-invalid", "true");
      else c.removeAttribute("aria-invalid");
    }
    if (!r.corect) {
      fb(`Scrie un docstring pentru fiecare funcție, măcar o propoziție. Îi lipsește: ${r.detalii.join(", ")}.`, "bad");
      return;
    }
    salveaza();
    corect();
    ctx.rezolva();
  });
  const fb = feedback(corp);
  if (ctx.deja) corect();
}

inregistreaza("alegere", monteazaAlegere);
inregistreaza("cosuri", monteazaCosuri);
inregistreaza("ordine", monteazaOrdine);
inregistreaza("potrivire", monteazaPotrivire);
inregistreaza("click", monteazaClick);
inregistreaza("gol", monteazaGol);
inregistreaza("glisor", monteazaGlisor);
inregistreaza("pas", monteazaPas);
inregistreaza("copiere", monteazaCopiere);
inregistreaza("cod", monteazaCod);
inregistreaza("constructor", monteazaConstructor);
inregistreaza("functie", monteazaFunctie);
inregistreaza("docstring", monteazaDocstring);

// ---------- montare ----------

function citesteConfig(radacinaEx) {
  const s = radacinaEx.querySelector('script[type="application/json"]');
  return JSON.parse(s ? s.textContent : "{}");
}

export function monteazaTot(radacina, { stare, python } = {}) {
  for (const ex of radacina.querySelectorAll(".ex[data-tip]:not(.montat):not(.ex-eroare)")) {
    const monteaza = registru.get(ex.dataset.tip);
    const id = ex.dataset.id;
    if (!monteaza || !id) continue;
    let config;
    try {
      config = citesteConfig(ex);
    } catch {
      ex.classList.add("ex-eroare");
      ex.append(el("p", "ex-fb bad", "Exercițiul nu s-a putut încărca."));
      continue;
    }
    let facut = !!(stare && (stare.ia("rezolvate", {}) || {})[id]);
    const deja = facut;
    const antet = el("div", "ex-antet");
    if (config.titlu) antet.append(el("h3", "ex-titlu", config.titlu));
    antet.append(el("span", "ex-badge", "Rezolvat"));
    const corp = el("div", "ex-corp");
    ex.append(antet, corp);
    ex.classList.add("montat");
    if (facut) ex.classList.add("rezolvat");
    const ctx = {
      id,
      deja,
      stare,
      python,
      rezolvat: () => facut,
      rezolva() {
        if (facut) return;
        facut = true;
        ex.classList.add("rezolvat");
        if (stare) stare.pune("rezolvate", { ...(stare.ia("rezolvate", {}) || {}), [id]: true });
        ex.dispatchEvent(new CustomEvent("ex:rezolvat", { bubbles: true, detail: { id } }));
      },
    };
    try {
      monteaza(corp, config, ctx);
    } catch (err) {
      console.error(`Exercitiul ${id} nu s-a putut monta:`, err);
      ex.classList.remove("montat", "rezolvat");
      ex.classList.add("ex-eroare");
      antet.remove();
      corp.remove();
      ex.append(el("p", "ex-fb bad", "Exercițiul nu s-a putut încărca."));
    }
  }
}
