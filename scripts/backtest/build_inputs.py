#!/usr/bin/env python3
"""Assemble one dataset per past season for the KenPom backtest.

Reads (none of these inputs or the output are committed; see .gitignore):
  data/kenpom_history/tournamentProb_YYYY.txt   KenPom pre-tournament round odds (2022-2025)
  data/kenpom_history/tournamentProbs_2026.csv  same, 2026
  data/kenpom_history/pomroy_YYYY.txt           KenPom ratings table. 2022-2025 are END OF SEASON
                                                (they include tournament games); 2026 is pre-tournament
  data/backtest_cache/torvik/YYYY_team_results_daily.csv
                                                Barttorvik daily ratings, used as the pre-tournament
                                                stand-in for KenPom ratings (downloaded if missing)
  data/history.csv, data/danny_history.csv      the two rooms' sales, results and payouts

Writes data/kenpom_history/_work/seasons.json: for each season the 64 bracket slots (First Four
pairs are one slot, as they are sold), each with KenPom odds, ratings from each source, rounds
won, and what each room paid and received.

Usage: python scripts/backtest/build_inputs.py
"""
import csv
import difflib
import io
import json
import re
import sys
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KP_DIR = ROOT / "data" / "kenpom_history"
TV_DIR = ROOT / "data" / "backtest_cache" / "torvik"
OUT = KP_DIR / "_work" / "seasons.json"

SEASONS = [2022, 2023, 2024, 2025, 2026]
# The Monday after Selection Sunday: every conference final is in, no tournament game is.
PRE_TOURNAMENT_DATE = {2022: "20220314", 2023: "20230313", 2024: "20240318", 2025: "20250317", 2026: "20260316"}
REGION = {"W": "WEST", "S": "SOUTH", "E": "EAST", "MW": "MIDWEST"}
TORVIK_BUNDLE = "https://barttorvik.com/timemachine/bundles/{year}_team_results_daily.zip"

# KenPom name -> Barttorvik name, where they differ.
TORVIK_ALIASES = {
    "N.C. State": "North Carolina St.",
    "Louisiana": "Louisiana Lafayette",
    "Charleston": "College of Charleston",
    "McNeese": "McNeese St.",
    "SIUE": "SIU Edwardsville",
}


def norm(name):
    s = name.lower().replace("&", " and ")
    s = re.sub(r"[.'’()]", "", s)
    s = re.sub(r"\bsaint\b", "st", s)
    s = re.sub(r"\bstate\b", "st", s)
    return re.sub(r"\s+", " ", s).strip()


def pct(v):
    """KenPom prints odds as percentages; '<.001' means under 0.001%."""
    v = v.strip()
    if v.startswith("<"):
        return 0.0005 / 100.0
    return float(v) / 100.0


def read_odds(year):
    """-> {(region, seed): [(team, [6 probs]), ...]} with First Four pairs sharing a key."""
    teams = {}
    txt_path = KP_DIR / f"tournamentProb_{year}.txt"
    csv_path = KP_DIR / f"tournamentProbs_{year}.csv"
    if txt_path.exists():
        pat = re.compile(r"^\s*(\d{1,2})(MW|W|S|E)\s+(.*?)\s+((?:\S+\s+){5}\S+)\s*$")
        for line in txt_path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            m = pat.match(line)
            if m:
                teams[(REGION[m.group(2)], int(m.group(1)), m.group(3))] = [pct(v) for v in m.group(4).split()]
    elif csv_path.exists():
        for row in csv.reader(csv_path.read_text(encoding="utf-8-sig").splitlines()):
            m = re.match(r"^(\d{1,2})(MW|W|S|E)$", row[0].strip()) if row else None
            if m:
                teams[(REGION[m.group(2)], int(m.group(1)), row[1].strip())] = [pct(v) for v in row[2:8]]
    else:
        raise SystemExit(f"No KenPom odds file for {year} in {KP_DIR}")
    slots = defaultdict(list)
    for (region, seed, team), probs in teams.items():
        slots[(region, seed)].append((team, probs))
    return slots


def read_kenpom_table(year):
    """-> {team: {rating, adj_o, adj_o_rank, adj_d, adj_d_rank, adj_t, luck, record}}"""
    out = {}
    path = KP_DIR / f"pomroy_{year}.txt"
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        f = line.rstrip("\r").split("\t")
        if len(f) < 13 or not f[0].strip().isdigit():
            continue
        team = re.sub(r"\s+\d+$", "", f[1].strip())
        out[team] = {
            "rating": float(f[4]), "adj_o": float(f[5]), "adj_o_rank": int(f[6]),
            "adj_d": float(f[7]), "adj_d_rank": int(f[8]), "adj_t": float(f[9]),
            "luck": float(f[11]), "record": f[3].strip(),
        }
    return out


def read_torvik(year):
    """-> {team: {...}} as of the pre-tournament date. Downloads the season bundle if needed."""
    path = TV_DIR / f"{year}_team_results_daily.csv"
    if not path.exists():
        TV_DIR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(TORVIK_BUNDLE.format(year=year), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            z = zipfile.ZipFile(io.BytesIO(resp.read()))
        path.write_bytes(z.read(z.namelist()[0]))
    want = PRE_TOURNAMENT_DATE[year]
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["date"] != want:
                continue
            adjoe, adjde = float(r["adjoe"]), float(r["adjde"])
            out[r["team"]] = {
                "rating": round(adjoe - adjde, 2), "adj_o": round(adjoe, 1), "adj_o_rank": int(r["oe_rk"]),
                "adj_d": round(adjde, 1), "adj_d_rank": int(r["de_rk"]), "adj_t": round(float(r["adjt"]), 1),
                "record": r["record"],
            }
    if not out:
        raise SystemExit(f"No Barttorvik rows dated {want} in {path}")
    return out


def lookup(table, kp_name, aliases, problems, label):
    by_norm = {norm(k): k for k in table}
    for cand in (aliases.get(kp_name), kp_name):
        if cand and norm(cand) in by_norm:
            return table[by_norm[norm(cand)]]
    close = difflib.get_close_matches(norm(kp_name), list(by_norm), n=3, cutoff=0.6)
    problems.append(f"{label}: no match for {kp_name!r}; closest {[by_norm[c] for c in close]}")
    return None


def combine(parts):
    """A First Four slot gets the average of its two teams, as data/teams_2026.csv does."""
    parts = [p for p in parts if p]
    if not parts:
        return None
    out = {}
    for k in ("rating", "adj_o", "adj_d", "adj_t", "luck"):
        vals = [p[k] for p in parts if k in p]
        if vals:
            out[k] = round(sum(vals) / len(vals), 3)
    for k in ("adj_o_rank", "adj_d_rank"):
        out[k] = int(round(sum(p[k] for p in parts) / len(parts)))
    out["record"] = "/".join(p["record"] for p in parts)
    return out


def final_four_pairs(slots):
    """Which regions meet in the Final Four: the split where each half's P(reach final) sums to 1."""
    regions = sorted({r for r, _ in slots})
    reach_final = {r: sum(p[4] for (rr, _), ts in slots.items() if rr == r for _, p in ts) for r in regions}
    best = None
    a = regions[0]
    for b in regions[1:]:
        rest = [r for r in regions if r not in (a, b)]
        err = abs(reach_final[a] + reach_final[b] - 1) + abs(reach_final[rest[0]] + reach_final[rest[1]] - 1)
        if best is None or err < best[0]:
            best = (err, [[a, b], rest])
    return best[1], best[0]


def read_history(path):
    by_year = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            by_year[int(r["year"])].append({
                "team": r["team"].strip(), "seed": int(r["seed"]), "region": (r.get("region") or "").strip().upper(),
                "bidder": (r.get("bidder") or "").strip(), "price": float(r["price_paid"] or 0),
                "won": int(float(r["rounds_won"] or 0)), "payout": float(r["payout_received"] or 0),
            })
    return by_year


def infer_payouts(rows):
    """Per-winner payout for each round as a share of the pot, from what was actually paid."""
    pot = sum(r["price"] for r in rows)
    share = {}
    for k in range(7):
        ratios = Counter(round(r["payout"] / pot, 5) for r in rows if r["won"] == k)
        share[k] = ratios.most_common(1)[0][0] if ratios else 0.0
    names = ["R64", "R32", "Sweet 16", "Elite 8", "Final Four", "Championship"]
    return pot, {names[k - 1]: round(share[k] - share[k - 1], 6) for k in range(1, 7)}


def main():
    jay = read_history(ROOT / "data" / "history.csv")
    danny = read_history(ROOT / "data" / "danny_history.csv")
    seasons, problems, notes = [], [], []

    for year in SEASONS:
        slots_raw = read_odds(year)
        if len(slots_raw) != 64:
            raise SystemExit(f"{year}: expected 64 bracket slots, found {len(slots_raw)}")
        pairs, pair_err = final_four_pairs(slots_raw)
        kp_table = read_kenpom_table(year)
        tv_table = read_torvik(year)

        slots = []
        for (region, seed), teams in sorted(slots_raw.items()):
            members = [t for t, _ in teams]
            slot = {
                "region": region, "seed": seed, "name": "/".join(members), "members": members,
                "kp_odds": [round(sum(p[k] for _, p in teams), 6) for k in range(6)],
                "kenpom_table": combine([lookup(kp_table, m, {}, problems, f"{year} KenPom table") for m in members]),
                "torvik_pre": combine([lookup(tv_table, m, TORVIK_ALIASES, problems, f"{year} Barttorvik") for m in members]),
            }
            slots.append(slot)

        totals = [round(sum(s["kp_odds"][k] for s in slots), 3) for k in range(6)]
        notes.append(f"{year}: KenPom odds sum to {totals} (expect 32/16/8/4/2/1); Final Four pairs {pairs} (misfit {pair_err:.3f})")

        by_key = {(s["region"], s["seed"]): s for s in slots}
        rooms = {}
        if year in jay:
            pot, payouts = infer_payouts(jay[year])
            rooms["jay"] = {"pot": pot, "payouts": payouts}
            for r in jay[year]:
                s = by_key[(r["region"], r["seed"])]
                s["won"] = r["won"]
                s["jay"] = {k: r[k] for k in ("team", "bidder", "price", "payout")}
                sim = max(difflib.SequenceMatcher(None, norm(r["team"]), norm(m)).ratio() for m in s["members"])
                if sim < 0.5:
                    notes.append(f"{year} Jay name check: history {r['team']!r} sits in slot {s['name']!r} ({region_seed(s)})")
        if year in danny:
            pot, payouts = infer_payouts(danny[year])
            rooms["danny"] = {"pot": pot, "payouts": payouts}
            for seed in range(1, 17):
                rows = [r for r in danny[year] if r["seed"] == seed]
                cands = [s for s in slots if s["seed"] == seed]
                scored = sorted(((best_sim(r["team"], s), i, j) for i, r in enumerate(rows) for j, s in enumerate(cands)), reverse=True)
                used_r, used_s = set(), set()
                for sim, i, j in scored:
                    if i in used_r or j in used_s:
                        continue
                    used_r.add(i); used_s.add(j)
                    r, s = rows[i], cands[j]
                    s["danny"] = {k: r[k] for k in ("team", "bidder", "price", "payout")}
                    if "won" in s and s["won"] != r["won"]:
                        problems.append(f"{year} Danny: {r['team']!r} matched to {s['name']!r} but rounds won differ ({r['won']} vs {s['won']})")
                    if sim < 0.5:
                        notes.append(f"{year} Danny name check: {r['team']!r} -> {s['name']!r} (similarity {sim:.2f})")
        missing = [s["name"] for s in slots if "won" not in s]
        if missing:
            problems.append(f"{year}: no result for {missing}")
        seasons.append({"year": year, "final_four_pairs": pairs, "rooms": rooms, "slots": slots})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(seasons, indent=1))
    print("\n".join(notes))
    if problems:
        print("\nPROBLEMS:\n" + "\n".join(problems))
        sys.exit(1)
    print(f"\nWrote {OUT.relative_to(ROOT)}: {len(seasons)} seasons")


def region_seed(s):
    return f"{s['region']} {s['seed']}"


def best_sim(history_name, slot):
    """Similarity of a hand-typed history name to a slot, allowing 'A/B' pairs and abbreviations."""
    parts = [p for p in re.split(r"/", history_name) if p]
    best = 0.0
    for p in parts:
        for m in slot["members"]:
            a, b = norm(p), norm(m)
            sim = difflib.SequenceMatcher(None, a, b).ratio()
            if a and (b.startswith(a) or a.startswith(b)):
                sim = max(sim, 0.9)
            best = max(best, sim)
    return best


if __name__ == "__main__":
    main()
