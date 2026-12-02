import { creeazaStare } from "./stare.js";
import { initNav } from "./nav.js";

const stare = creeazaStare();
initNav(stare);

// Pentru celelalte module si pentru probele din browser.
window.lectia2 = { stare };
