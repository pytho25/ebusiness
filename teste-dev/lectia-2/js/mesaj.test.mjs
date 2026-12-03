import { test } from "node:test";
import assert from "node:assert/strict";
import { compuneMesaj } from "../../../lectia-2/assets/js/mesaj.js";

const U = "https://exemplu.ro/lectia-2/pachet.zip";
const CAMARA = "import pandas as pd\n\ndef rezultat_lunar(df, luna):\n    return 1\n";

test("mesajul contine adresa pachetului si camara.py intreg", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: [] });
  assert.ok(m.includes(U));
  assert.ok(m.includes(CAMARA));
});

test("mesajul cere cei patru pasi in ordine", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: [] });
  const poz = ["descarcă", "camara.py", "requirements.txt", "testele"].map((t) => m.indexOf(t));
  assert.ok(poz.every((p) => p >= 0), String(poz));
  assert.deepEqual([...poz].sort((a, b) => a - b), poz);
  assert.equal(new Set(poz).size, 4);
});

test("mesajul cere ca functiile sa ramana neschimbate", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: [] });
  assert.match(m, /fără nicio schimbare/);
  assert.match(m, /nu repara/i);
  assert.match(m, /AGENTS\.md/);
  assert.match(m, /camara_sablon\.py/);
});

test("gardul de cod este mai lung decat orice sir de accente grave din cod", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: 'x = "```"\ny = "````"', neterminate: [] });
  assert.ok(m.includes("\n`````python\n"));
  assert.ok(m.includes('y = "````"\n`````\n'));
  const simplu = compuneMesaj({ urlPachet: U, camaraPy: "x = 1", neterminate: [] });
  assert.ok(simplu.includes("\n```python\nx = 1\n```\n"));
});

test("functiile neterminate sunt numite in mesaj", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: ["rata_conversie", "grafic_canale"] });
  assert.match(m, /rata_conversie/);
  assert.match(m, /grafic_canale/);
  assert.match(m, /neterminat/);
  assert.match(m, /Nu le completa acum/);
  assert.match(m, /Dacă îți cer mai târziu să le completezi, fă-o/);
  const fara = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: [] });
  assert.doesNotMatch(fara, /neterminat/);
});

test("fara liniuta de dialog", () => {
  for (const neterminate of [[], ["rata_conversie"]]) {
    const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate });
    assert.ok(!m.includes(String.fromCharCode(0x2014)) && !m.includes(String.fromCharCode(0x2013)));
  }
});

test("mesajul cere Python direct din .venv, fara activare", () => {
  const m = compuneMesaj({ urlPachet: U, camaraPy: CAMARA, neterminate: [] });
  assert.ok(m.includes(".venv/bin/python"));
  assert.ok(m.includes(".venv\\Scripts\\python.exe"));
  assert.ok(m.includes("fără să activezi"));
});
