import { test } from "node:test";
import assert from "node:assert/strict";
import {
  verificaAlegere,
  verificaCosuri,
  verificaOrdine,
  verificaPotrivire,
  verificaClick,
  verificaGol,
  calculeazaGlisor,
} from "../../../lectia-2/assets/js/verifica.js";

test("verificaAlegere: varianta corecta si una gresita", () => {
  const c = { variante: ["a", "b", "c"], corect: 1 };
  assert.equal(verificaAlegere(c, 1).corect, true);
  assert.equal(verificaAlegere(c, 0).corect, false);
  assert.deepEqual(verificaAlegere(c, 2).detalii, { indice: 2, corect: 1 });
});

const cosuri = {
  cartonase: [
    { text: "pret", cos: "numar" },
    { text: "canal", cos: "text" },
    { text: "venit", cos: "numar" },
  ],
};

test("verificaCosuri: asezare corecta", () => {
  const r = verificaCosuri(cosuri, ["numar", "text", "numar"]);
  assert.equal(r.corect, true);
  assert.deepEqual(r.detalii, []);
});

test("verificaCosuri: detalii enumera doar cartonasele gresite", () => {
  const r = verificaCosuri(cosuri, ["numar", "numar", "numar"]);
  assert.equal(r.corect, false);
  assert.deepEqual(r.detalii, [1]);
});

test("verificaCosuri: un cartonas neasezat conteaza ca gresit", () => {
  const r = verificaCosuri(cosuri, ["numar", "text", null]);
  assert.equal(r.corect, false);
  assert.deepEqual(r.detalii, [2]);
});

test("verificaOrdine: ordinea data in config este acceptata si una gresita nu", () => {
  const c = { acceptate: [[0, 1, 2]] };
  assert.equal(verificaOrdine(c, [0, 1, 2]).corect, true);
  assert.equal(verificaOrdine(c, [1, 0, 2]).corect, false);
  assert.equal(verificaOrdine(c, [0, 1]).corect, false);
});

test("verificaOrdine: accepta a doua ordine valida din config.acceptate", () => {
  const c = {
    acceptate: [
      [0, 1, 2],
      [1, 0, 2],
    ],
  };
  assert.equal(verificaOrdine(c, [1, 0, 2]).corect, true);
  assert.equal(verificaOrdine(c, [2, 1, 0]).corect, false);
});

test("verificaPotrivire: perechi corecte si cu o greseala", () => {
  const c = { stanga: ["a", "b", "c"], dreapta: ["x", "y", "z"], potriviri: [2, 0, 1] };
  assert.equal(verificaPotrivire(c, [2, 0, 1]).corect, true);
  const r = verificaPotrivire(c, [2, 1, 1]);
  assert.equal(r.corect, false);
  assert.deepEqual(r.detalii, [1]);
  assert.equal(verificaPotrivire(c, [2, 0, null]).corect, false);
});

test("verificaClick: tinta unica si lista de tinte acceptate", () => {
  assert.equal(verificaClick({ corect: "r1" }, "r1").corect, true);
  assert.equal(verificaClick({ corect: "r1" }, "r2").corect, false);
  const c = { corect: ["a", "b"] };
  assert.equal(verificaClick(c, "b").corect, true);
  assert.equal(verificaClick(c, "c").corect, false);
});

test("verificaGol: spatii si tipul ghilimelelor nu conteaza", () => {
  const c = { goluri: [{ acceptate: ['"Reclame"'] }] };
  assert.equal(verificaGol(c, ["'Reclame'"]).corect, true);
  assert.equal(verificaGol(c, [' "Reclame" ']).corect, true);
  assert.equal(verificaGol(c, ['"reclame"']).corect, false);
});

test("verificaGol: gol necompletat sau gresit apare in detalii", () => {
  const c = { goluri: [{ acceptate: ["a"] }, { acceptate: ["b", "c"] }, { acceptate: ["d"] }] };
  const r = verificaGol(c, ["a", "c", null]);
  assert.equal(r.corect, false);
  assert.deepEqual(r.detalii, [2]);
  assert.equal(verificaGol(c, ["a", "c", "d"]).corect, true);
});

const glisor = {
  cod: "pret = {pret}\ncomenzi = {comenzi}\nvenit = pret * comenzi",
  glisoare: [
    { nume: "pret", min: 50, max: 300, pas: 10, val: 100 },
    { nume: "comenzi", min: 10, max: 100, pas: 5, val: 40 },
  ],
  rezultat: { op: "*", argumente: ["pret", "comenzi"], eticheta: "venit" },
};

test("calculeazaGlisor: pret 150 si comenzi 60 dau venit 9000", () => {
  const r = calculeazaGlisor(glisor, { pret: 150, comenzi: 60 });
  assert.equal(r.rezultat, 9000);
  assert.equal(r.cod, "pret = 150\ncomenzi = 60\nvenit = pret * comenzi");
});

test("calculeazaGlisor: foloseste valorile implicite pentru ce lipseste", () => {
  const r = calculeazaGlisor(glisor, { pret: 150 });
  assert.equal(r.rezultat, 150 * 40);
  assert.match(r.cod, /comenzi = 40/);
});
