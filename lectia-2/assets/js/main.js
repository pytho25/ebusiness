import { creeazaStare } from "./stare.js";
import { initNav } from "./nav.js";
import { monteazaTot } from "./exercitii.js";

const stare = creeazaStare();
initNav(stare);
// `python` il aduce Task 6; exercitiile fara cod nu il folosesc.
monteazaTot(document, { stare, python: undefined });

// Pentru celelalte module si pentru probele din browser.
window.lectia2 = { stare };
