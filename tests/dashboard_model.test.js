// Run with: node --test tests/*.test.js
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("fs");
const path = require("path");
const { loadModel, ROOT } = require("../scripts/backtest/load_model.js");

const { api } = loadModel();

// ── A made-up field whose real Final Four pairing is known ──
const BRACKET_ORDER = [1, 16, 8, 9, 5, 12, 4, 13, 6, 11, 3, 14, 7, 10, 2, 15];
const REGION_STRENGTH = { EAST: 5, SOUTH: 0, NORTH: 2, WEST: 0 };
const REAL_PAIRS = [["EAST", "SOUTH"], ["NORTH", "WEST"]];
const win = (a, b) => 1 / (1 + Math.pow(10, -(a - b) / 12));

/** Exact chance of winning each of the six rounds, for 64 teams listed in bracket order. */
function exactOdds(teams) {
  let alive = teams.map(() => 1);
  const out = teams.map(() => []);
  for (let size = 2; size <= 64; size *= 2) {
    const next = teams.map(() => 0);
    for (let start = 0; start < 64; start += size) {
      const half = size / 2;
      for (let i = start; i < start + size; i++) {
        const opp = i < start + half ? start + half : start;
        let p = 0;
        for (let j = opp; j < opp + half; j++) p += alive[j] * win(teams[i].rating, teams[j].rating);
        next[i] = alive[i] * p;
      }
    }
    alive = next;
    alive.forEach((v, i) => out[i].push(v));
  }
  return out;
}

/**
 * listed: the order the regions appear in the teams file.
 * Team names are REGION-seed, so the 1-seeds sort EAST, NORTH, SOUTH, WEST: sorting by
 * name alone would pair EAST with NORTH, which is not the real bracket.
 */
function makeField({ listed, withOdds }) {
  const teams = [];
  for (const region of REAL_PAIRS.flat()) {
    for (const seed of BRACKET_ORDER) {
      teams.push({
        name: `${region}-${seed}`, seed, region,
        rating: 30 - 2.4 * (seed - 1) + REGION_STRENGTH[region],
        regionOrder: listed.indexOf(region),
      });
    }
  }
  if (withOdds) {
    const odds = exactOdds(teams);
    teams.forEach((t, i) => { t.kenpom_probs = odds[i]; });
  }
  return teams.sort((a, b) => a.seed - b.seed || a.name.localeCompare(b.name)); // as the dashboard sorts
}

const pairs = (order) => [[order[0], order[1]].sort(), [order[2], order[3]].sort()].sort();
const sumOver = (teams, regions, f) => teams.filter((t) => regions.includes(t.region)).reduce((s, t) => s + f(t), 0);

test("with KenPom odds loaded, the Final Four pairing is read from the odds", () => {
  assert.equal(typeof api.finalFourRegionOrder, "function", "the dashboard has no finalFourRegionOrder()");
  const teams = makeField({ listed: ["EAST", "NORTH", "SOUTH", "WEST"], withOdds: true }); // file lists them wrongly
  assert.deepEqual(pairs(api.finalFourRegionOrder(teams)), pairs(REAL_PAIRS.flat()));
});

test("without KenPom odds, regions pair in the order the teams file lists them", () => {
  assert.equal(typeof api.finalFourRegionOrder, "function", "the dashboard has no finalFourRegionOrder()");
  const teams = makeField({ listed: ["EAST", "SOUTH", "NORTH", "WEST"], withOdds: false });
  assert.deepEqual([...api.finalFourRegionOrder(teams)], ["EAST", "SOUTH", "NORTH", "WEST"]);
});

test("each half of the real bracket sends exactly one team to the final", () => {
  const teams = makeField({ listed: ["EAST", "NORTH", "SOUTH", "WEST"], withOdds: true });
  const field = api.getFieldModel(teams);
  for (const half of REAL_PAIRS) {
    const finalists = sumOver(teams, half, (t) => field.get(t.name).finalProbs[4]);
    assert.ok(Math.abs(finalists - 1) < 1e-6, `${half.join(" + ")} sends ${finalists.toFixed(4)} teams to the final`);
  }
});

test("the simulator's two finalists come from opposite halves of the real bracket", () => {
  const teams = makeField({ listed: ["EAST", "NORTH", "SOUTH", "WEST"], withOdds: true });
  const nSims = 300;
  const sims = api.simulateTournament(teams, nSims);
  let sameHalf = 0;
  for (let s = 0; s < nSims; s++) {
    const finalists = teams.filter((t) => sims[t.name][s] >= 5);
    assert.equal(finalists.length, 2);
    const halfOf = (t) => REAL_PAIRS.findIndex((h) => h.includes(t.region));
    if (halfOf(finalists[0]) === halfOf(finalists[1])) sameHalf++;
  }
  assert.equal(sameHalf, 0, `${sameHalf} of ${nSims} simulated finals were between teams from the same half`);
});

/** The field with one slot's odds entered `missing` first-round wins short, as a mis-entered First Four slot is. */
function fieldShortBy(missing) {
  const teams = makeField({ listed: ["EAST", "SOUTH", "NORTH", "WEST"], withOdds: true });
  const slot = teams.find((t) => t.seed === 9 && t.region === "WEST");
  const keep = 1 - missing / slot.kenpom_probs[0];
  slot.kenpom_probs = slot.kenpom_probs.map((p) => p * keep);
  return teams;
}

test("a First Four slot entered as the average of its two teams is flagged", () => {
  assert.equal(typeof api.checkKenpomOdds, "function", "the dashboard has no checkKenpomOdds()");
  // Two 11-seeds at about 20% each: the slot should read 0.40 and reads 0.20.
  assert.match(api.checkKenpomOdds(fieldShortBy(0.20)) || "", /First Four/);
});

test("a weak First Four slot entered at half its odds is still flagged", () => {
  assert.equal(typeof api.checkKenpomOdds, "function", "the dashboard has no checkKenpomOdds()");
  // The slot should read 0.20 and reads 0.10.
  assert.match(api.checkKenpomOdds(fieldShortBy(0.10)) || "", /First Four/);
});

test("complete KenPom odds, and a field with none, raise no flag", () => {
  assert.equal(typeof api.checkKenpomOdds, "function", "the dashboard has no checkKenpomOdds()");
  assert.equal(api.checkKenpomOdds(makeField({ listed: ["EAST", "SOUTH", "NORTH", "WEST"], withOdds: true })), null);
  assert.equal(api.checkKenpomOdds(makeField({ listed: ["EAST", "SOUTH", "NORTH", "WEST"], withOdds: false })), null);
});

test("complete KenPom odds typed to two decimals raise no flag", () => {
  assert.equal(typeof api.checkKenpomOdds, "function", "the dashboard has no checkKenpomOdds()");
  const teams = makeField({ listed: ["EAST", "SOUTH", "NORTH", "WEST"], withOdds: true });
  for (const t of teams) t.kenpom_probs = t.kenpom_probs.map((p) => Math.round(p * 100) / 100);
  assert.equal(api.checkKenpomOdds(teams), null);
});

test("data/teams_2026.csv: the KenPom first-round odds add up to 32 winners", () => {
  const lines = fs.readFileSync(path.join(ROOT, "data", "teams_2026.csv"), "utf8").trim().split(/\r?\n/);
  const col = lines[0].split(",").indexOf("kenpom_r64");
  const total = lines.slice(1).reduce((s, line) => s + parseFloat(line.split(",")[col]), 0);
  assert.ok(Math.abs(total - 32) < 0.05, `they add up to ${total.toFixed(3)}`);
});
