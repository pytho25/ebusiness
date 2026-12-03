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
  verificaCod,
  liniaConstructor,
  verificaConstructor,
  verificaDocstring,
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

test("verificaCod: valoarea ultimei expresii sau textul afisat", () => {
  const c = { asteptat: "18088.0" };
  assert.deepEqual(verificaCod(c, { ok: true, valoare: "18088.0", stdout: "" }), { corect: true, detalii: "valoare" });
  assert.deepEqual(verificaCod(c, { ok: true, valoare: null, stdout: "18088.0  \n" }), { corect: true, detalii: "stdout" });
  assert.deepEqual(verificaCod(c, { ok: true, valoare: "2", stdout: "" }), { corect: false, detalii: "diferit" });
});

test("verificaCod: rularea cu eroare nu se rezolva niciodata", () => {
  const r = verificaCod({ asteptat: "2" }, { ok: false, valoare: null, stdout: "2\n", eroare: "NameError" });
  assert.deepEqual(r, { corect: false, detalii: "eroare" });
});

test("verificaCod: fara asteptat, orice rulare reusita; cu lista, oricare din lista", () => {
  assert.equal(verificaCod({}, { ok: true, valoare: null, stdout: "" }).corect, true);
  const c = { asteptat: ["a\nb", "c"] };
  assert.equal(verificaCod(c, { ok: true, valoare: null, stdout: "a\r\nb\n" }).corect, true);
  assert.equal(verificaCod(c, { ok: true, valoare: "'c'", stdout: "" }).corect, false);
});

test("liniaConstructor: sablonul implicit, cu goluri pentru ce nu e ales", () => {
  assert.equal(liniaConstructor({}, {}), 'df.groupby("___")["___"].___()');
  assert.equal(
    liniaConstructor({}, { grupeaza: "luna", coloana: "contributie", operatie: "sum" }),
    'df.groupby("luna")["contributie"].sum()'
  );
});

test("liniaConstructor: sablon si liste proprii", () => {
  const c = {
    liste: [
      { nume: "canal", eticheta: "Canal", optiuni: ["Email", "Reclame"] },
      { nume: "luna", eticheta: "Luna", optiuni: ["septembrie"] },
    ],
    sablon: 'df[(df["canal"] == "{canal}") & (df["luna"] == "{luna}")]',
  };
  assert.equal(liniaConstructor(c, { canal: "Email", luna: "septembrie" }), 'df[(df["canal"] == "Email") & (df["luna"] == "septembrie")]');
});

test("verificaConstructor: alegerile gresite sau lipsa apar in detalii", () => {
  const c = { corect: { grupeaza: "luna", coloana: "contributie", operatie: "sum" } };
  assert.deepEqual(verificaConstructor(c, { grupeaza: "luna", coloana: "contributie", operatie: "sum" }), { corect: true, detalii: [] });
  assert.deepEqual(verificaConstructor(c, { grupeaza: "luna", coloana: "venit" }), { corect: false, detalii: ["coloana", "operatie"] });
});

test("verificaDocstring: un docstring gol, de spatii sau prea scurt nu se accepta", () => {
  const c = { functii: [{ nume: "a" }, { nume: "b" }, { nume: "c" }] };
  const bun = "Descrie ce face functia.";
  assert.deepEqual(verificaDocstring(c, { a: bun, b: bun, c: bun }), { corect: true, detalii: [] });
  assert.deepEqual(verificaDocstring(c, { a: bun, b: "", c: "   \n  " }), { corect: false, detalii: ["b", "c"] });
  assert.deepEqual(verificaDocstring(c, { a: bun, b: "scurt" }), { corect: false, detalii: ["b", "c"] });
  assert.deepEqual(verificaDocstring(c, { a: bun, b: bun, c: "   x   " }), { corect: false, detalii: ["c"] });
});

test("verificaConstructor: fara corect, e destul ca toate listele sa fie alese", () => {
  assert.equal(verificaConstructor({}, { grupeaza: "canal", coloana: "venit", operatie: "max" }).corect, true);
  assert.deepEqual(verificaConstructor({}, { grupeaza: "canal" }), { corect: false, detalii: ["coloana", "operatie"] });
});
