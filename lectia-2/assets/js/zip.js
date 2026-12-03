// Arhiva ZIP fara compresie (metoda 0), scrisa de mana. Modul pur: nu atinge document sau retea.
// Nume si continut text in UTF-8, cu indicatorul de nume UTF-8 (bit 11) pus, data fixa in antet.

const DOS_ORA = 0;
const DOS_DATA = ((2026 - 1980) << 9) | (1 << 5) | 1; // 1 ianuarie 2026
const INDICATOR_UTF8 = 0x0800;
const VERSIUNE = 20;

const TABEL_CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();

function crc32(octeti) {
  let c = 0xffffffff;
  for (let i = 0; i < octeti.length; i++) c = TABEL_CRC[(c ^ octeti[i]) & 255] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

const codare = new TextEncoder();

function inOcteti(continut) {
  return typeof continut === "string" ? codare.encode(continut) : continut;
}

// fisiere: [{nume, continut: string | Uint8Array}]; intoarce arhiva ca Uint8Array.
export function creeazaZip(fisiere) {
  const intrari = fisiere.map((f) => {
    const nume = codare.encode(f.nume);
    const date = inOcteti(f.continut);
    return { nume, date, crc: crc32(date) };
  });
  let dimensiune = 22;
  for (const e of intrari) dimensiune += 30 + 46 + 2 * e.nume.length + e.date.length;
  const out = new Uint8Array(dimensiune);
  const v = new DataView(out.buffer);
  let p = 0;
  const u16 = (x) => {
    v.setUint16(p, x, true);
    p += 2;
  };
  const u32 = (x) => {
    v.setUint32(p, x, true);
    p += 4;
  };
  const octeti = (b) => {
    out.set(b, p);
    p += b.length;
  };

  for (const e of intrari) {
    e.pozitie = p;
    u32(0x04034b50);
    u16(VERSIUNE);
    u16(INDICATOR_UTF8);
    u16(0);
    u16(DOS_ORA);
    u16(DOS_DATA);
    u32(e.crc);
    u32(e.date.length);
    u32(e.date.length);
    u16(e.nume.length);
    u16(0);
    octeti(e.nume);
    octeti(e.date);
  }
  const inceputDirector = p;
  for (const e of intrari) {
    u32(0x02014b50);
    u16(VERSIUNE);
    u16(VERSIUNE);
    u16(INDICATOR_UTF8);
    u16(0);
    u16(DOS_ORA);
    u16(DOS_DATA);
    u32(e.crc);
    u32(e.date.length);
    u32(e.date.length);
    u16(e.nume.length);
    u16(0);
    u16(0);
    u16(0);
    u16(0);
    u32(0);
    u32(e.pozitie);
    octeti(e.nume);
  }
  const marimeDirector = p - inceputDirector;
  u32(0x06054b50);
  u16(0);
  u16(0);
  u16(intrari.length);
  u16(intrari.length);
  u32(marimeDirector);
  u32(inceputDirector);
  u16(0);
  return out;
}
