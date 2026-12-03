import { creeazaStare } from "./stare.js";
import { initNav } from "./nav.js";
import { monteazaTot } from "./exercitii.js";
import { creeazaPython } from "./python.js";
import { initPredare } from "./predare.js";

const TEXT_PYTHON = {
  neincarcat: "",
  incarca: "Python: se încarcă",
  gata: "Python: gata",
  eroare: "Python: nu s-a încărcat",
};

const stare = creeazaStare();
const python = creeazaPython();

// Indicatorul din bara de sus; se leaga inainte de initNav, care poate porni Python imediat.
const indicator = document.getElementById("stare-python");
function arataStarePython(s) {
  indicator.dataset.stare = s;
  indicator.textContent = TEXT_PYTHON[s];
}
arataStarePython(python.stare());
python.laSchimbare(arataStarePython);

initNav(stare, python);
monteazaTot(document, { stare, python });
initPredare({ stare });

// Pentru celelalte module si pentru probele din browser.
window.lectia2 = { stare, python };
