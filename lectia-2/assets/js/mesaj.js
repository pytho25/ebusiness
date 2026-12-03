// Mesajul pe care studentul il da lui Pi. Modul pur: nu atinge document, retea sau stare.

// Gardul blocului de cod este mai lung decat orice sir de accente grave din cod.
function gard(cod) {
  let cel_mai_lung = 0;
  for (const m of cod.matchAll(/`+/g)) cel_mai_lung = Math.max(cel_mai_lung, m[0].length);
  return "`".repeat(Math.max(3, cel_mai_lung + 1));
}

export function compuneMesaj({ urlPachet, camaraPy, neterminate = [] }) {
  const g = gard(camaraPy);
  const cod = camaraPy.replace(/\n+$/, "");
  const linii = [
    "Vreau să continui lucrul într-un folder pregătit pentru mine. Fă pașii de mai jos, în ordine.",
    "",
    `1. Pachetul este la adresa ${urlPachet} . Mai întâi descarcă-l și dezarhivează-l într-un folder nou, numit camara-lectia-2. Dacă dezarhivarea creează un folder în interior, mută conținutul astfel încât fișierele să stea direct în camara-lectia-2.`,
    "",
    "2. Scrie în folder fișierul camara.py cu exact conținutul de mai jos, fără nicio schimbare: nu corecta, nu reformata, nu adăuga nimic. Dacă fișierul există deja, înlocuiește-l.",
    "",
    `${g}python`,
    cod,
    g,
    "",
  ];
  if (neterminate.length > 0) {
    linii.push(
      `Funcțiile ${neterminate.join(", ")} sunt neterminate: în camara.py au rămas ca schelet, iar încercarea mea este în comentarii. Nu le completa acum, la pornire: vreau să văd rezultatul sincer al testelor. Dacă îți cer mai târziu să le completezi, fă-o.`,
      "",
    );
  }
  linii.push(
    "3. În folderul camara-lectia-2 creează un mediu Python (.venv) și instalează în el pachetele din requirements.txt, rulând Python direct din .venv (.venv/bin/python pe macOS, .venv\\Scripts\\python.exe pe Windows), fără să activezi mediul.",
    "",
    "4. Șterge fișierul camara_sablon.py, apoi rulează testele din folderul teste cu pytest. Spune-mi ce teste au trecut și ce teste nu au trecut. Nu repara nimic și nu modifica niciun fișier ca să treacă testele.",
    "",
    "La final citește AGENTS.md din folder, apoi așteaptă întrebările mele.",
  );
  return linii.join("\n") + "\n";
}
