import { test } from "node:test";
import assert from "node:assert/strict";
import { creeazaStare } from "../../../lectia-2/assets/js/stare.js";

const CHEIE = "lectia2.v1";

function depozitFals(initial = {}) {
  const date = new Map(Object.entries(initial));
  return {
    date,
    getItem: (k) => (date.has(k) ? date.get(k) : null),
    setItem: (k, v) => date.set(k, String(v)),
    removeItem: (k) => date.delete(k),
  };
}

test("pune apoi ia intoarce valoarea, si dupa recreare din acelasi depozit", () => {
  const depozit = depozitFals();
  const stare = creeazaStare(depozit);
  stare.pune("ecran", "proba-2");
  stare.pune("rezolvate", { a: true });
  assert.equal(stare.ia("ecran"), "proba-2");
  assert.deepEqual(stare.ia("rezolvate"), { a: true });
  assert.ok(depozit.date.has(CHEIE));

  const alta = creeazaStare(depozit);
  assert.equal(alta.ia("ecran"), "proba-2");
  assert.deepEqual(alta.ia("rezolvate"), { a: true });
  assert.equal(alta.ia("lipsa", 42), 42);
  assert.equal(alta.ia("lipsa"), undefined);
});

test("depozit cu JSON stricat sub cheie: porneste gol, nu arunca", () => {
  const depozit = depozitFals({ [CHEIE]: "{nu e json" });
  let stare;
  assert.doesNotThrow(() => { stare = creeazaStare(depozit); });
  assert.equal(stare.ia("ecran", "implicit"), "implicit");
  stare.pune("ecran", "proba-1");
  assert.equal(stare.ia("ecran"), "proba-1");

  const nuObiect = creeazaStare(depozitFals({ [CHEIE]: "[1,2]" }));
  assert.equal(nuObiect.ia("ecran", "x"), "x");
});

test("depozit care arunca la setItem: pune merge in memorie, nu arunca", () => {
  const depozit = {
    getItem: () => null,
    setItem: () => { throw new Error("cota depasita"); },
    removeItem: () => {},
  };
  const stare = creeazaStare(depozit);
  assert.doesNotThrow(() => stare.pune("ecran", "proba-3"));
  assert.equal(stare.ia("ecran"), "proba-3");
});

test("depozit undefined: merge in memorie", () => {
  const stare = creeazaStare(undefined);
  stare.pune("ecran", "proba-1");
  assert.equal(stare.ia("ecran"), "proba-1");
  assert.doesNotThrow(() => stare.sterge());
  assert.equal(stare.ia("ecran", "gol"), "gol");
});

test("localStorage global al carui getter arunca: merge in memorie, nu arunca", () => {
  const descriptor = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
  Object.defineProperty(globalThis, "localStorage", {
    get() { throw new Error("SecurityError"); },
    configurable: true,
  });
  try {
    let stare;
    assert.doesNotThrow(() => { stare = creeazaStare(); });
    stare.pune("ecran", "proba-2");
    assert.equal(stare.ia("ecran"), "proba-2");
  } finally {
    if (descriptor) Object.defineProperty(globalThis, "localStorage", descriptor);
    else delete globalThis.localStorage;
  }
});

test("laSchimbare este chemat cu cheia schimbata", () => {
  const stare = creeazaStare(depozitFals());
  const apeluri = [];
  stare.laSchimbare((cheie, valoare) => apeluri.push([cheie, valoare]));
  stare.pune("ecran", "proba-2");
  stare.pune("functii", { f: 1 });
  assert.deepEqual(apeluri, [["ecran", "proba-2"], ["functii", { f: 1 }]]);
  stare.sterge();
  assert.equal(apeluri.length, 3);
  assert.equal(apeluri[2][0], null);
});

test("sterge goleste starea si depozitul", () => {
  const depozit = depozitFals();
  const stare = creeazaStare(depozit);
  stare.pune("ecran", "proba-2");
  stare.sterge();
  assert.equal(stare.ia("ecran"), undefined);
  assert.equal(depozit.date.has(CHEIE), false);
});
