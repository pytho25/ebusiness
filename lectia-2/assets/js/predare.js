// Slide-ul de predare: arhiva construita in browser si mesajul pentru Pi.
// Starea functiilor vine din stare.js (functii[nume] = {corp, doc, trecut}); fisierele pachetului
// se aduc cu fetch din pachet/ (lista este in pachet/continut.json, scrisa de scripts/impacheteaza.py).

import { compuneCamara, NUME_FUNCTII } from "./camara.js";
import { creeazaZip } from "./zip.js";
import { compuneMesaj } from "./mesaj.js";

const PACHET = new URL("../../pachet/", import.meta.url);
const FOLDER = "camara-lectia-2";
const NUME_ARHIVA = "camara-lectia-2.zip";
const NU_INTRA = new Set(["camara_sablon.py", "continut.json"]);
const PRIMUL_ACT_CU_BUTON = 4;

const decodor = new TextDecoder("utf-8");

async function aduOcteti(cale) {
  const r = await fetch(new URL(cale, PACHET));
  if (!r.ok) throw new Error(`HTTP ${r.status} pentru ${cale}`);
  return new Uint8Array(await r.arrayBuffer());
}

export function neterminate(functii) {
  const f = functii || {};
  return NUME_FUNCTII.filter((n) => f[n]?.trecut !== true);
}

// Toate fisierele sau nimic: orice esec de retea arunca, nu se produce o arhiva partiala.
async function aduPachetul() {
  const lista = JSON.parse(decodor.decode(await aduOcteti("continut.json")));
  if (!Array.isArray(lista) || lista.some((n) => typeof n !== "string")) throw new Error("continut.json invalid");
  const fisiere = await Promise.all(
    lista.map(async (nume) => ({ nume, octeti: await aduOcteti(nume) })),
  );
  return fisiere;
}

async function aduSablon() {
  return decodor.decode(await aduOcteti("camara_sablon.py"));
}

export async function construiesteArhiva(functii) {
  const [fisiere, sablon] = await Promise.all([aduPachetul(), aduSablon()]);
  const intrari = fisiere
    .filter((f) => !NU_INTRA.has(f.nume))
    .map((f) => ({ nume: `${FOLDER}/${f.nume}`, continut: f.octeti }));
  intrari.push({
    nume: `${FOLDER}/camara.py`,
    continut: compuneCamara(sablon, functii, { doarTrecute: true }),
  });
  return creeazaZip(intrari);
}

function estePeFisier() {
  return location.protocol === "file:";
}

function el(eticheta, clasa, text) {
  const e = document.createElement(eticheta);
  if (clasa) e.className = clasa;
  if (text != null) e.textContent = text;
  return e;
}

function arata(fb, text, fel = "") {
  fb.className = `ex-fb ${fel}`.trim();
  fb.replaceChildren(text);
}

function arataEroare(fb, text, reincearca) {
  fb.className = "ex-fb bad";
  const b = el("button", "btn ghost", "Încearcă din nou");
  b.type = "button";
  b.addEventListener("click", reincearca);
  fb.replaceChildren(`${text} `, b);
}

function salveazaFisier(octeti) {
  const url = URL.createObjectURL(new Blob([octeti], { type: "application/zip" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = NUME_ARHIVA;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}

export function initPredare({ stare }) {
  const functii = () => stare.ia("functii", {}) || {};

  // Descarcarea arhivei: aceeasi pentru butonul din slide si cel din meniu.
  async function descarca(fb, buton) {
    arata(fb, "Se pregătește arhiva...");
    if (buton) buton.disabled = true;
    try {
      salveazaFisier(await construiesteArhiva(functii()));
      arata(fb, `Arhiva ${NUME_ARHIVA} a fost descărcată.`, "ok");
    } catch {
      const motiv = estePeFisier()
        ? "Arhiva nu se poate construi dintr-un fișier deschis direct de pe disc. Deschide lecția de la adresa ei de pe web."
        : "Nu s-au putut aduce fișierele pachetului. Verifică conexiunea la internet.";
      arataEroare(fb, motiv, () => descarca(fb, buton));
    } finally {
      if (buton) buton.disabled = false;
    }
  }

  // Slide-ul de predare
  const bArhiva = document.getElementById("pr-arhiva");
  const bMesaj = document.getElementById("pr-mesaj");
  const lista = document.getElementById("pr-lista");
  const fbArhiva = document.getElementById("pr-fb-arhiva");
  const fbMesaj = document.getElementById("pr-fb-mesaj");
  const zonaText = document.getElementById("pr-text");
  const nota = document.getElementById("pr-nota-fisier");

  function deseneazaLista() {
    if (!lista) return;
    const f = functii();
    lista.replaceChildren(
      ...NUME_FUNCTII.map((n) => {
        const gata = f[n]?.trecut === true;
        const li = el("li", gata ? "pr-gata" : "pr-nu");
        li.dataset.nume = n;
        li.dataset.stare = gata ? "terminata" : "neterminata";
        li.append(el("span", "pr-semn", gata ? "✔" : "✘"), el("code", null, n));
        if (!gata) li.append(el("span", "pr-eticheta", "neterminată, se trimite scheletul"));
        return li;
      }),
    );
  }

  if (bArhiva) bArhiva.addEventListener("click", () => descarca(fbArhiva, bArhiva));

  async function copiaza() {
    arata(fbMesaj, "Se pregătește mesajul...");
    let text;
    try {
      const f = functii();
      const camaraPy = compuneCamara(await aduSablon(), f, { doarTrecute: true });
      text = compuneMesaj({
        urlPachet: new URL("pachet.zip", location.href).href,
        camaraPy,
        neterminate: neterminate(f),
      });
    } catch {
      arataEroare(fbMesaj, "Nu s-a putut pregăti mesajul. Verifică conexiunea la internet.", copiaza);
      return;
    }
    try {
      await navigator.clipboard.writeText(text);
      zonaText.hidden = true;
      arata(fbMesaj, "Copiat. Lipește-l în Pi.", "ok");
    } catch {
      // clipboard lipsa sau blocat (context nesigur, permisiune refuzata): textul se copiaza cu mana
      zonaText.value = text;
      zonaText.hidden = false;
      arata(fbMesaj, "Nu am putut copia automat. Mesajul este selectat mai jos: apasă Ctrl+C (sau Cmd+C).");
      zonaText.focus();
      zonaText.select();
    }
  }

  if (bMesaj) {
    if (estePeFisier()) {
      bMesaj.disabled = true;
      if (nota) nota.hidden = false;
    } else {
      bMesaj.addEventListener("click", copiaza);
    }
  }

  // Butonul din meniul paginii, de la actul 4 incolo
  const loc = document.getElementById("loc-descarcare");
  let bMeniu = null;
  if (loc) {
    bMeniu = el("button", "btn", "Descarcă arhiva mea");
    bMeniu.type = "button";
    bMeniu.id = "bDescarca";
    bMeniu.hidden = true;
    const fbMeniu = el("p", "ex-fb");
    fbMeniu.setAttribute("role", "status");
    bMeniu.addEventListener("click", () => descarca(fbMeniu, bMeniu));
    loc.replaceChildren(bMeniu, fbMeniu);
  }

  function actulCurent() {
    const id = stare.ia("ecran", null);
    const ecran = [...document.querySelectorAll("main .screen")].find((s) => s.dataset.id === id);
    return Number(ecran?.dataset.act ?? 0);
  }

  function actualizeaza() {
    deseneazaLista();
    if (bMeniu) bMeniu.hidden = !(actulCurent() >= PRIMUL_ACT_CU_BUTON);
  }

  stare.laSchimbare(actualizeaza);
  actualizeaza();
}
