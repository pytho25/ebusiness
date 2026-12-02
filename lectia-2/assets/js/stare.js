// Starea lectiei, salvata in localStorage sub o singura cheie.
// Nu atinge window/document/localStorage la import: depozitul vine ca argument.

const CHEIE = "lectia2.v1";

function citeste(depozit) {
  try {
    const brut = depozit && depozit.getItem(CHEIE);
    if (!brut) return {};
    const val = JSON.parse(brut);
    return val && typeof val === "object" && !Array.isArray(val) ? val : {};
  } catch {
    return {};
  }
}

// Accesul la localStorage poate arunca (date de site blocate, iframe izolat).
function depozitImplicit() {
  try {
    return globalThis.localStorage;
  } catch {
    return undefined;
  }
}

export function creeazaStare(depozit = depozitImplicit()) {
  let date = citeste(depozit);
  const ascultatori = [];

  function salveaza() {
    try {
      if (depozit) depozit.setItem(CHEIE, JSON.stringify(date));
    } catch {
      // depozit plin sau blocat: starea ramane doar in memorie
    }
  }

  function anunta(cheie, valoare) {
    for (const cb of ascultatori) cb(cheie, valoare);
  }

  return {
    ia(cheie, implicit) {
      return Object.hasOwn(date, cheie) ? date[cheie] : implicit;
    },
    pune(cheie, valoare) {
      date[cheie] = valoare;
      salveaza();
      anunta(cheie, valoare);
    },
    sterge() {
      date = {};
      try {
        if (depozit) depozit.removeItem(CHEIE);
      } catch {
        // ignorat: memoria este deja goala
      }
      anunta(null, undefined);
    },
    laSchimbare(cb) {
      ascultatori.push(cb);
    },
  };
}
