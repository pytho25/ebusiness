// Navigarea intre ecrane. Partea pura (urmatorul, anterior, indiceValid) nu atinge DOM-ul;
// initNav leaga pagina de ea. Starea (ecranul curent) vine din stare.js.

export function urmatorul(ids, id) {
  if (!ids.includes(id)) return ids[0];
  return ids[Math.min(ids.indexOf(id) + 1, ids.length - 1)];
}

export function anterior(ids, id) {
  if (!ids.includes(id)) return ids[0];
  return ids[Math.max(ids.indexOf(id) - 1, 0)];
}

// Python se incarca din primul ecran al actului 1 incolo (acte = data-act al fiecarui ecran).
export function cerePython(acte, indice) {
  const primul = acte.indexOf("1");
  return primul >= 0 && indice >= primul;
}

// Minutele planificate pana la finalul actului dat, inclusiv el. note: [{act, minute}] in ordinea actelor.
export function minutePanaLa(note, act) {
  let suma = 0;
  for (const n of note) {
    suma += n.minute;
    if (n.act === act) return suma;
  }
  return suma;
}

let ctx = null;

function escapeaza(text) {
  const d = document.createElement("div");
  d.textContent = text;
  return d.innerHTML;
}

function seteazaDeschis(el, deschis) {
  el.hidden = !deschis;
}

function construiesteSina(ecrane) {
  const sina = document.getElementById("sina");
  const grupuri = [];
  ecrane.forEach((s, i) => {
    const act = s.dataset.act ?? "0";
    let g = grupuri[grupuri.length - 1];
    if (!g || g.act !== act) {
      g = { act, nume: s.dataset.actNume || "", indici: [] };
      grupuri.push(g);
    }
    g.indici.push(i);
  });
  sina.innerHTML = grupuri
    .map(
      (g) =>
        `<div class="seg" data-act="${escapeaza(g.act)}" style="flex:${g.indici.length} 1 0"><span class="seg-name">${escapeaza(g.nume)}</span><div class="seg-dots">` +
        g.indici
          .map(
            (i) =>
              `<button type="button" class="dot" data-i="${i}" title="${escapeaza(ecrane[i].dataset.title || "")}" aria-label="Ecranul ${i + 1}: ${escapeaza(ecrane[i].dataset.title || "")}"></button>`,
          )
          .join("") +
        `</div></div>`,
    )
    .join("");
}

function construiesteCuprins(ecrane) {
  document.getElementById("cuprins").innerHTML =
    `<ol>` +
    ecrane
      .map(
        (s, i) =>
          `<li><button type="button" data-id="${escapeaza(s.dataset.id)}"><span>${i + 1}</span><span>${escapeaza(s.dataset.title || s.dataset.id)}</span></button></li>`,
      )
      .join("") +
    `</ol>`;
}

function deseneaza() {
  const { ecrane, ids, curent } = ctx;
  const i = ids.indexOf(curent);
  ecrane.forEach((s, k) => {
    s.hidden = k !== i;
    s.classList.toggle("enter", k === i);
  });
  document.querySelectorAll("#sina .dot").forEach((d) => {
    const k = Number(d.dataset.i);
    d.classList.toggle("cur", k === i);
    d.classList.toggle("done", k < i);
    if (k === i) d.setAttribute("aria-current", "step");
    else d.removeAttribute("aria-current");
  });
  document.querySelectorAll("#sina .seg").forEach((g) => {
    g.classList.toggle("on", g.dataset.act === (ecrane[i].dataset.act ?? "0"));
  });
  document.querySelectorAll("#cuprins button").forEach((b) => {
    b.classList.toggle("cur", b.dataset.id === curent);
  });
  deseneazaNote(ecrane[i].dataset.act ?? "0");
  document.getElementById("numar").textContent = `${i + 1} / ${ids.length}`;
  document.getElementById("bInapoi").disabled = i === 0;
  document.getElementById("bInainte").disabled = i === ids.length - 1;
  document.title = `${ecrane[i].dataset.title || "Lecția 2"} · Lecția 2`;
}

// Notele profesorului: se vede doar nota actului curent, cu minutele din plan.
function deseneazaNote(act) {
  const note = [...document.querySelectorAll("#note-continut .nota")];
  const plan = note.map((n) => ({ act: n.dataset.act, minute: Number(n.dataset.minute) || 0 }));
  const total = plan.reduce((a, n) => a + n.minute, 0);
  note.forEach((n) => {
    n.hidden = n.dataset.act !== act;
    const ceas = n.querySelector(".nota-plan");
    if (ceas && !n.hidden) {
      ceas.textContent = `${n.dataset.minute} min pentru acest act · plan până la final: ${minutePanaLa(plan, act)} min din ${total}`;
    }
  });
}

export function mergiLa(id, { focus = true } = {}) {
  if (!ctx) return;
  const tinta = ctx.ids.includes(id) ? id : ctx.ids[0];
  ctx.curent = tinta;
  ctx.stare.pune("ecran", tinta);
  deseneaza();
  // in fundal: navigarea nu asteapta; dupa o eroare, reincercarea vine din exercitiu
  const { python } = ctx;
  if (python && python.stare() === "neincarcat" && cerePython(ctx.acte, ctx.ids.indexOf(tinta))) {
    python.porneste().catch(() => {});
  }
  if (focus) {
    const titlu = ctx.ecrane[ctx.ids.indexOf(tinta)].querySelector("h1,h2");
    if (titlu) {
      titlu.tabIndex = -1;
      titlu.focus({ preventScroll: true });
    }
  }
}

export function inainte() {
  if (ctx) mergiLa(urmatorul(ctx.ids, ctx.curent));
}

export function inapoi() {
  if (ctx) mergiLa(anterior(ctx.ids, ctx.curent));
}

function cuprins(deschis) {
  const el = document.getElementById("peste");
  seteazaDeschis(el, deschis);
  if (deschis) document.getElementById("peste-inchide").focus();
}

function note(deschis) {
  const el = document.getElementById("sertar");
  seteazaDeschis(el, deschis);
  document.getElementById("tNote").setAttribute("aria-pressed", String(deschis));
}

function meniu(deschis) {
  seteazaDeschis(document.getElementById("meniu"), deschis);
  document.getElementById("tMeniu").setAttribute("aria-expanded", String(deschis));
}

function esteScriere(el) {
  return !!(el && el.closest && el.closest("input,textarea,select,[contenteditable=''],[contenteditable='true'],[data-fara-taste]"));
}

function laTasta(e) {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "Escape") {
    if (!document.getElementById("peste").hidden) cuprins(false);
    else if (!document.getElementById("sertar").hidden) note(false);
    else if (!document.getElementById("meniu").hidden) meniu(false);
    return;
  }
  if (esteScriere(e.target)) return;
  if (!document.getElementById("peste").hidden) return;
  switch (e.key) {
    case "ArrowRight":
      e.preventDefault();
      inainte();
      break;
    case "ArrowLeft":
      e.preventDefault();
      inapoi();
      break;
    case "Home":
      e.preventDefault();
      mergiLa(ctx.ids[0]);
      break;
    case "End":
      e.preventDefault();
      mergiLa(ctx.ids[ctx.ids.length - 1]);
      break;
    case "o":
    case "O":
      cuprins(true);
      break;
    case "n":
    case "N":
      note(document.getElementById("sertar").hidden);
      break;
    default:
  }
}

// Leaga pagina: gaseste ecranele, construieste sina si cuprinsul, deschide ecranul salvat.
// `python` (din python.js, optional) porneste la intrarea in actul 1.
export function initNav(stare, python) {
  const ecrane = [...document.querySelectorAll("main .screen")];
  const ids = ecrane.map((s) => s.dataset.id);
  const acte = ecrane.map((s) => s.dataset.act ?? "0");
  ctx = { stare, python, ecrane, ids, acte, curent: ids[0] };

  construiesteSina(ecrane);
  construiesteCuprins(ecrane);

  document.getElementById("bInainte").addEventListener("click", inainte);
  document.getElementById("bInapoi").addEventListener("click", inapoi);
  document.getElementById("sina").addEventListener("click", (e) => {
    const d = e.target.closest(".dot");
    if (d) mergiLa(ids[Number(d.dataset.i)]);
  });
  document.getElementById("cuprins").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-id]");
    if (b) {
      cuprins(false);
      mergiLa(b.dataset.id);
    }
  });
  document.getElementById("tCuprins").addEventListener("click", () => cuprins(true));
  document.getElementById("peste-inchide").addEventListener("click", () => cuprins(false));
  document.getElementById("tNote").addEventListener("click", () => note(document.getElementById("sertar").hidden));
  document.getElementById("sertar-inchide").addEventListener("click", () => note(false));
  document.getElementById("tMeniu").addEventListener("click", () => meniu(document.getElementById("meniu").hidden));
  document.getElementById("bReset").addEventListener("click", () => {
    stare.sterge();
    // reincarcare: editoarele montate si insemnele „Rezolvat” nu raman
    location.reload();
  });
  document.addEventListener("keydown", laTasta);

  mergiLa(stare.ia("ecran", ids[0]), { focus: false });
}
