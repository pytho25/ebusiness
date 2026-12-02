import { test } from "node:test";
import assert from "node:assert/strict";
import { urmatorul, anterior } from "../../../lectia-2/assets/js/nav.js";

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
