import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { creeazaZip } from "../../../lectia-2/assets/js/zip.js";

const RADACINA = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
// LECTIA2_PYTHON_DEV: doar pentru a proba ramura "lipseste Python" (de exemplu o cale care nu exista)
const PYTHON = process.env.LECTIA2_PYTHON_DEV || join(RADACINA, ".venv-dev", "bin", "python");
// Daca lipseste, testele care au nevoie de Python sunt SARITE cu motiv vizibil in raportul node (# SKIP), nu trec in tacere.
const FARA_PYTHON = existsSync(PYTHON) ? false : `sarit: lipseste ${PYTHON} (creeaza .venv-dev)`;

const CITESTE = `
import sys, zipfile, json
z = zipfile.ZipFile(sys.argv[1])
out = {"testzip": z.testzip(), "fisiere": {}, "flaguri": {}}
for i in z.infolist():
    out["fisiere"][i.filename] = z.read(i).hex()
    out["flaguri"][i.filename] = [i.flag_bits, i.compress_type]
print(json.dumps(out))
`;

function citeste(octeti) {
  const dir = mkdtempSync(join(tmpdir(), "zip-"));
  const cale = join(dir, "a.zip");
  writeFileSync(cale, octeti);
  const r = spawnSync(PYTHON, ["-I", "-c", CITESTE, cale], { encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  return JSON.parse(r.stdout);
}

const hex = (octeti) => Buffer.from(octeti).toString("hex");
const hexText = (t) => Buffer.from(t, "utf8").toString("hex");

test("arhiva este citita corect de zipfile din Python", { skip: FARA_PYTHON }, () => {
  const zip = creeazaZip([
    { nume: "camara-lectia-2/camara.py", continut: "x = 1\n" },
    { nume: "camara-lectia-2/date/căutare.txt", continut: "Căutare ăîâșț" },
  ]);
  assert.ok(zip instanceof Uint8Array);
  const r = citeste(zip);
  assert.equal(r.testzip, null);
  assert.deepEqual(Object.keys(r.fisiere), ["camara-lectia-2/camara.py", "camara-lectia-2/date/căutare.txt"]);
  assert.equal(r.fisiere["camara-lectia-2/camara.py"], hexText("x = 1\n"));
  assert.equal(r.fisiere["camara-lectia-2/date/căutare.txt"], hexText("Căutare ăîâșț"));
  // indicatorul de nume UTF-8 (bit 11), fara compresie
  for (const [flag, metoda] of Object.values(r.flaguri)) {
    assert.equal(flag & 0x800, 0x800);
    assert.equal(metoda, 0);
  }
});

test("fisier gol si fisier binar", { skip: FARA_PYTHON }, () => {
  const binar = new Uint8Array(70000);
  for (let i = 0; i < binar.length; i++) binar[i] = (i * 7 + (i >> 8)) & 255;
  const zip = creeazaZip([
    { nume: "gol.txt", continut: "" },
    { nume: "date.bin", continut: binar },
    { nume: "octeti.bin", continut: Uint8Array.of(0, 255, 128, 10, 13) },
  ]);
  const r = citeste(zip);
  assert.equal(r.testzip, null);
  assert.equal(r.fisiere["gol.txt"], "");
  assert.equal(r.fisiere["date.bin"], hex(binar));
  assert.equal(r.fisiere["octeti.bin"], "00ff800a0d");
});

test("fara fisiere: arhiva goala valida", { skip: FARA_PYTHON }, () => {
  const r = citeste(creeazaZip([]));
  assert.deepEqual(r.fisiere, {});
});

test("CRC-32 cunoscut si arhiva reproductibila", () => {
  const zip = creeazaZip([{ nume: "a", continut: "123456789" }]);
  const v = new DataView(zip.buffer, zip.byteOffset, zip.byteLength);
  assert.equal(v.getUint32(0, true), 0x04034b50);
  assert.equal(v.getUint32(14, true), 0xcbf43926);
  assert.deepEqual(creeazaZip([{ nume: "a", continut: "123456789" }]), zip);
});
