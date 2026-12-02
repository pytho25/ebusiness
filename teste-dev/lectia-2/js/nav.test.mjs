import { test } from "node:test";
import assert from "node:assert/strict";
import { urmatorul, anterior, cerePython } from "../../../lectia-2/assets/js/nav.js";

const ID = ["a", "b", "c"];

test("urmatorul si anterior raman in limite", () => {
  assert.equal(urmatorul(ID, "a"), "b");
  assert.equal(urmatorul(ID, "c"), "c");
  assert.equal(anterior(ID, "c"), "b");
  assert.equal(anterior(ID, "a"), "a");
});

test("id necunoscut: cade pe primul ecran", () => {
  assert.equal(urmatorul(ID, "zzz"), "a");
  assert.equal(anterior(ID, undefined), "a");
});

test("cerePython: de la primul ecran al actului 1 incolo, inclusiv actele de dupa", () => {
  const acte = ["0", "0", "1", "1", "2"];
  assert.equal(cerePython(acte, 0), false);
  assert.equal(cerePython(acte, 1), false);
  assert.equal(cerePython(acte, 2), true);
  assert.equal(cerePython(acte, 4), true);
  assert.equal(cerePython(["0", "0"], 1), false);
});
