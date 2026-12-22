#!/usr/bin/env node
/**
 * Run the dashboard's own model on each past season.
 *
 * The model code is everything in dashboard/calcutta_dashboard.jsx above the first UI
 * component (see load_model.js). It is loaded as-is; three small text patches expose settings that are
 * hard-coded there (the KenPom weight per round, the weight on the opponent-by-opponent
 * model, and the profile adjustments) so alternatives can be scored. With the default
 * settings the patched code gives the same numbers as the unpatched code, and this
 * script checks that on every run.
 *
 * Reads  data/kenpom_history/_work/seasons.json   (from build_inputs.py)
 * Writes data/kenpom_history/_work/model_out.json (round probabilities per slot, per run)
 *
 * Usage: node scripts/backtest/run_model.js
 */
const fs = require("fs");
const path = require("path");
const { loadModel, ROOT } = require("./load_model.js");

const WORK = path.join(ROOT, "data", "kenpom_history", "_work");
const SHIPPED = { kpWeight: [0, 0.9, 0.7, 0.7, 0.7, 0.7], bracketWeight: 0.8, profile: true };

/** Expose the three hard-coded settings. Each patch must match the model code exactly once. */
function exposeSettings(code) {
  const patch = (re, to) => {
    const n = (code.match(new RegExp(re.source, "g")) || []).length;
    if (n !== 1) throw new Error(`Patch ${re} matched ${n} times; the model code has changed`);
    code = code.replace(re, to);
  };
  const mix = (i) => `kenpomProbs[i] * __opts.kpWeight[${i}] + bp * (1 - __opts.kpWeight[${i}])`;
  patch(/if \(i === 0\) return bp;/, `if (i === 0) return ${mix(0)};`);
  patch(/if \(i === 1\) return kenpomProbs\[i\] \* 0\.9 \+ bp \* 0\.1;/, `if (i === 1) return ${mix(1)};`);
  patch(/return kenpomProbs\[i\] \* 0\.7 \+ bp \* 0\.3;/, `return ${mix("i")};`);
  patch(/const BRACKET_WEIGHT = 0\.80;/, "const BRACKET_WEIGHT = __opts.bracketWeight;");
  patch(/if \(Math\.abs\(profileAdj - 1\.0\) > 0\.001\) \{/, "if (__opts.profile && Math.abs(profileAdj - 1.0) > 0.001) {");
  return code;
}

/**
 * Team objects as the dashboard builds them from teams.csv.
 * listed: the order the teams file lists the regions in. By default the real bracket order,
 * so runs without KenPom odds pair the regions correctly too.
 */
function buildTeams(season, { ratings, odds, listed }) {
  const order = listed || season.final_four_pairs.flat();
  const teams = season.slots.map((s) => {
    const t = { name: s.name, seed: s.seed, region: s.region, regionOrder: order.indexOf(s.region) };
    if (ratings) {
      const r = s[ratings];
      for (const k of ["rating", "adj_o", "adj_d", "adj_o_rank", "adj_d_rank", "adj_t", "luck"]) {
        if (r[k] != null) t[k] = r[k];
      }
    }
    if (odds) t.kenpom_probs = s.kp_odds.slice();
    return t;
  });
  return teams.sort((a, b) => a.seed - b.seed || a.name.localeCompare(b.name));
}

const pairKey = (order) => JSON.stringify([[order[0], order[1]].sort(), [order[2], order[3]].sort()].sort());

function runField(model, teams, opts) {
  Object.assign(model.ctx.__opts, SHIPPED, opts || {});
  const field = model.api.getFieldModel(teams);
  const out = {};
  for (const t of teams) {
    const m = field.get(t.name);
    out[`${t.region} ${t.seed}`] = {
      final: Array.from(m.finalProbs), bracket: Array.from(m.bracketProbs), profileAdj: m.profileAdj,
    };
  }
  return out;
}

/** data/teams_2026.csv exactly as the dashboard would load it. */
function repoTeams2026() {
  const lines = fs.readFileSync(path.join(ROOT, "data", "teams_2026.csv"), "utf8").trim().split(/\r?\n/);
  const head = lines[0].split(",");
  const num = (v) => (v === undefined || v.trim() === "" ? null : parseFloat(v));
  const fileOrder = [];
  const teams = lines.slice(1).map((line) => {
    const row = Object.fromEntries(line.split(",").map((v, i) => [head[i], v]));
    const region = row.region.toUpperCase();
    if (!fileOrder.includes(region)) fileOrder.push(region);
    const t = { name: row.name, seed: parseInt(row.seed, 10), region, regionOrder: fileOrder.indexOf(region) };
    for (const k of ["rating", "adj_o", "adj_d", "adj_o_rank", "adj_d_rank", "adj_t", "luck"]) {
      if (num(row[k]) != null) t[k] = num(row[k]);
    }
    const kp = ["kenpom_r64", "kenpom_r32", "kenpom_s16", "kenpom_e8", "kenpom_f4", "kenpom_champ"].map((k) => num(row[k]));
    if (kp[0] != null && kp[5] != null) t.kenpom_probs = kp.map((v) => v || 0);
    return t;
  });
  return teams.sort((a, b) => a.seed - b.seed || a.name.localeCompare(b.name));
}

const RUNS = {
  // What the dashboard shows with nothing but the bracket.
  seeds: { inputs: { ratings: null, odds: false } },
  // Ratings only, pre-tournament (Barttorvik).
  ratings: { inputs: { ratings: "torvik_pre", odds: false } },
  // The dashboard as shipped, fed pre-tournament ratings and KenPom's pre-tournament odds.
  shipped: { inputs: { ratings: "torvik_pre", odds: true } },
  // KenPom odds with no ratings loaded.
  odds_noratings: { inputs: { ratings: null, odds: true } },
  // Ratings from the KenPom table files. For 2022-2025 these are end-of-season numbers,
  // so they already contain the tournament: this run shows how much that flatters the model.
  ratings_table: { inputs: { ratings: "kenpom_table", odds: false } },
  shipped_table: { inputs: { ratings: "kenpom_table", odds: true } },
  // Alternatives to the shipped blend (pre-tournament ratings + KenPom odds throughout).
  shipped_noprofile: { inputs: { ratings: "torvik_pre", odds: true }, opts: { profile: false } },
  kp_r64: { inputs: { ratings: "torvik_pre", odds: true }, opts: { kpWeight: [1, 0.9, 0.7, 0.7, 0.7, 0.7] } },
  kp_r64_noprofile: { inputs: { ratings: "torvik_pre", odds: true }, opts: { kpWeight: [1, 0.9, 0.7, 0.7, 0.7, 0.7], profile: false } },
  kp100: { inputs: { ratings: "torvik_pre", odds: true }, opts: { kpWeight: [1, 1, 1, 1, 1, 1] } },
  kp100_noprofile: { inputs: { ratings: "torvik_pre", odds: true }, opts: { kpWeight: [1, 1, 1, 1, 1, 1], profile: false } },
  ratings_noprofile: { inputs: { ratings: "torvik_pre", odds: false }, opts: { profile: false } },
};
for (const w of [0, 0.25, 0.5, 0.75, 0.9]) {
  RUNS[`kpw_${w}`] = { inputs: { ratings: "torvik_pre", odds: true }, opts: { kpWeight: Array(6).fill(w), profile: false } };
}
for (const bw of [0, 0.4, 0.6, 0.8, 1.0]) {
  RUNS[`ratings_bw_${bw}`] = { inputs: { ratings: "torvik_pre", odds: false }, opts: { bracketWeight: bw } };
}

function main() {
  const seasons = JSON.parse(fs.readFileSync(path.join(WORK, "seasons.json"), "utf8"));
  const plain = loadModel();
  const model = loadModel({ transform: exposeSettings, globals: { __opts: { ...SHIPPED } } });
  const out = { runs: {}, pairs: {}, checks: [] };

  for (const season of seasons) {
    // The patches must not change anything at the shipped settings.
    const a = plain.api.getFieldModel(buildTeams(season, RUNS.shipped.inputs));
    const b = runField(model, buildTeams(season, RUNS.shipped.inputs));
    let worst = 0;
    for (const [name, m] of a) {
      const slot = season.slots.find((s) => s.name === name);
      b[`${slot.region} ${slot.seed}`].final.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - m.finalProbs[i])); });
    }
    out.checks.push(`${season.year}: patched vs unpatched model at shipped settings, largest difference ${worst.toExponential(1)}`);
    if (worst > 1e-12) throw new Error(`Patched model differs from the shipped one in ${season.year}`);

    // The dashboard has to find the real Final Four pairing from the KenPom odds even
    // when the teams file lists the regions in an order that pairs them wrongly.
    const real = season.final_four_pairs.flat();
    const wrongOrder = [real[0], real[2], real[1], real[3]];
    const found = model.api.finalFourRegionOrder(buildTeams(season, { ratings: null, odds: true, listed: wrongOrder }));
    out.pairs[season.year] = { real: season.final_four_pairs, dashboard: [[found[0], found[1]], [found[2], found[3]]] };
    if (pairKey(found) !== pairKey(real)) throw new Error(`${season.year}: Final Four pairing not recovered from the KenPom odds`);
    for (const [runName, run] of Object.entries(RUNS)) {
      (out.runs[runName] ||= {})[season.year] = runField(model, buildTeams(season, run.inputs), run.opts);
    }
    if (season.year === 2026) {
      // The repository's own 2026 file (real KenPom pre-tournament ratings; First Four odds averaged).
      (out.runs.repo_file ||= {})[2026] = runField(model, repoTeams2026());
    }
  }
  fs.writeFileSync(path.join(WORK, "model_out.json"), JSON.stringify(out));
  console.log(out.checks.join("\n"));
  for (const [y, p] of Object.entries(out.pairs)) {
    console.log(`${y}: Final Four pairs ${JSON.stringify(p.real)}; the dashboard reads the same from the KenPom odds`);
  }
  console.log(`Wrote model_out.json: ${Object.keys(out.runs).length} runs`);
}

main();
