import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { compuneCamara, NUME_FUNCTII } from "../../../lectia-2/assets/js/camara.js";

const AICI = new URL(".", import.meta.url);
const SABLON = readFileSync(new URL("../../../lectia-2/pachet/camara_sablon.py", import.meta.url), "utf8");
const REFERINTA = readFileSync(new URL("camara_referinta.py.txt", AICI), "utf8");
const SOLUTII = JSON.parse(readFileSync(new URL("camara_solutii.json", AICI), "utf8"));

test("numele functiilor sunt cele patru din lectie", () => {
  assert.deepEqual(NUME_FUNCTII, ["rezultat_lunar", "venit_pe_canal", "rata_conversie", "grafic_canale"]);
});

test("fara functii: rezultatul este sablonul neschimbat", () => {
  assert.equal(compuneCamara(SABLON, {}), SABLON);
  assert.equal(compuneCamara(SABLON, undefined), SABLON);
  assert.equal(compuneCamara(SABLON, { rezultat_lunar: { trecut: false } }), SABLON);
});

test("corpul studentului este indentat si pus intre marcaje", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "x = 1\nif x:\n    return x", trecut: true } });
  assert.match(
    out,
    /    # >>> corp:rezultat_lunar\n    x = 1\n    if x:\n        return x\n    # <<< corp:rezultat_lunar\n/,
  );
  // celelalte functii raman cu scheletul
  assert.match(out, /raise NotImplementedError\("venit_pe_canal nu este terminată"\)/);
  assert.doesNotMatch(out, /raise NotImplementedError\("rezultat_lunar/);
});

test("taburi si linii goale in corp: indentare cu spatii, liniile goale raman goale", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "if True:\n\treturn 1\n\n\t\t# adanc\nreturn 2\n\n", trecut: true } });
  assert.match(out, /    # >>> corp:rezultat_lunar\n    if True:\n        return 1\n\n            # adanc\n    return 2\n    # <<< corp:rezultat_lunar/);
  assert.ok(!out.includes("\t"));
});

test("taburi dupa spatii in indentare: toate devin spatii", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "if True:\n  \treturn 1\n\t  return 2", trecut: true } });
  assert.match(out, /    if True:\n          return 1\n          return 2\n/);
  assert.ok(!out.includes("\t"));
});

test("corp gol: ramane scheletul", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "  \n\n", trecut: true } });
  assert.equal(out, SABLON);
});

test("doarTrecute: functia netrecuta primeste scheletul si incercarea in comentariu", () => {
  const out = compuneCamara(SABLON, { rata_conversie: { corp: "return 1 +", trecut: false } }, { doarTrecute: true });
  assert.match(out, /raise NotImplementedError\("rata_conversie nu este terminată"\)/);
  assert.match(out, /# Încercarea ta, neterminată:\n    # return 1 \+/);
  assert.match(out, /# Încercarea ta, neterminată:\n    # return 1 \+\n    # <<< corp:rata_conversie/);
});

test("doarTrecute: functia trecuta ramane in fisier, cea netrecuta nu", () => {
  const out = compuneCamara(
    SABLON,
    { rezultat_lunar: { corp: "return 5", trecut: true }, venit_pe_canal: { corp: "return 6", trecut: false } },
    { doarTrecute: true },
  );
  assert.match(out, /    return 5\n/);
  assert.match(out, /# Încercarea ta, neterminată:\n    # return 6/);
  assert.doesNotMatch(out, /^    return 6$/m);
});

test("doarTrecute: o incercare cu docstring si ghilimele nu rupe fisierul", () => {
  const out = compuneCamara(
    SABLON,
    { rata_conversie: { corp: 'x = """\nlinie\n"""\n\treturn 1 +', doc: '"""text"""', trecut: false } },
    { doarTrecute: true },
  );
  // totul din incercare este comentariu: nicio linie de cod in plus
  assert.match(out, /    # x = """\n    # linie\n    # """\n    #     return 1 \+/);
  assert.match(out, /"""Comenzi la 100 de vizite/);
});

test("docstring cu trei ghilimele in text nu rupe fisierul", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "return 1", doc: 'Spune """salut""" apoi iesi"', trecut: true } });
  assert.match(out, /    # >>> doc:rezultat_lunar\n    """Spune '''salut''' apoi iesi" """\n    # <<< doc:rezultat_lunar/);
  // toate docstring-urile raman inchise: numar par de grupuri de trei ghilimele
  assert.equal((out.match(/"""/g) || []).length % 2, 0);
});

test("docstring cu backslash nu rupe fisierul", () => {
  const out = compuneCamara(SABLON, { rezultat_lunar: { corp: "return 1", doc: "Cale C:\\Users\\nume\\", trecut: true } });
  assert.match(out, /    # >>> doc:rezultat_lunar\n    """Cale C:\\\\Users\\\\nume\\\\"""\n    # <<< doc:rezultat_lunar/);
});

test("docstring multilinie este indentat", () => {
  const out = compuneCamara(SABLON, { venit_pe_canal: { corp: "return 1", doc: "Prima linie.\n\nA doua.", trecut: true } });
  assert.match(out, /    # >>> doc:venit_pe_canal\n    """Prima linie.\n\n    A doua."""\n    # <<< doc:venit_pe_canal/);
});

test("marcaj lipsa in sablon: eroare clara", () => {
  assert.throws(() => compuneCamara("def f():\n    pass\n", { rezultat_lunar: { corp: "return 1", trecut: true } }), /marcaj corp:rezultat_lunar/);
});

test("rezultatul pentru solutiile de referinta este identic cu compune() din Python", () => {
  assert.equal(compuneCamara(SABLON, SOLUTII), REFERINTA);
  assert.equal(compuneCamara(SABLON, SOLUTII, { doarTrecute: true }), REFERINTA);
});
