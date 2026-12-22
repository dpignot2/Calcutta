/**
 * Load the dashboard's model code so it can be run outside the browser.
 *
 * The model is everything in dashboard/calcutta_dashboard.jsx above the first UI component:
 * plain JavaScript, no React. It is evaluated as-is and the functions named in EXPORTS are
 * handed back. A name the dashboard does not define comes back undefined.
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..", "..");
const EXPORTS = [
  "getFieldModel", "computeRawTeamModel", "normalizeFieldProbs", "simulateTournament",
  "finalFourRegionOrder", "checkKenpomOdds", "ROUND_NAMES",
];

function modelSource() {
  const src = fs.readFileSync(path.join(ROOT, "dashboard", "calcutta_dashboard.jsx"), "utf8");
  const cut = src.indexOf("\nfunction HelpTip(");
  if (cut < 0) throw new Error("Could not find where the model code ends in calcutta_dashboard.jsx");
  return src.slice(0, cut);
}

/**
 * transform: optional function(code) -> code, for callers that need to expose a hard-coded setting.
 * globals: extra names visible to the model code.
 */
function loadModel({ transform, globals } = {}) {
  let code = modelSource();
  if (transform) code = transform(code);
  const ctx = vm.createContext({ React: {}, console, ...(globals || {}) });
  const picks = EXPORTS.map((n) => `${n}: typeof ${n} === "undefined" ? undefined : ${n}`).join(", ");
  const api = vm.runInContext(`${code}\n;({ ${picks} });`, ctx);
  return { api, ctx };
}

module.exports = { loadModel, ROOT };
