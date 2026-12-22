#!/usr/bin/env python3
"""Score the model runs from run_model.js against what happened.

Prints aggregate tables only (no team-level KenPom numbers), so the output is safe to share.

Usage: python scripts/backtest/analyze.py
"""
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "data" / "kenpom_history" / "_work"
ROUNDS = ["R64", "R32", "Sweet 16", "Elite 8", "Final Four", "Championship"]
FLOOR = 1e-6  # smallest probability any outcome is scored at
BANDS = [(0, 0.85, "at or under 85% of value"), (0.85, 1.15, "85-115%"), (1.15, 1.30, "115-130%"), (1.30, 9e9, "over 130%")]

seasons = {s["year"]: s for s in json.load(open(WORK / "seasons.json"))}
model = json.load(open(WORK / "model_out.json"))
runs = model["runs"]
key = lambda s: f"{s['region']} {s['seed']}"

# KenPom's own odds, untouched by the dashboard.
runs["kenpom_raw"] = {str(y): {key(s): {"final": s["kp_odds"]} for s in sea["slots"]} for y, sea in seasons.items()}


def exact_probs(reach):
    """P(win exactly k games) for k = 0..6 from P(win at least k) for k = 1..6."""
    r = [1.0] + list(reach) + [0.0]
    return [max(FLOOR, r[k] - r[k + 1]) for k in range(7)]


def slot_loss(run, year):
    """{slot: log loss on the number of games it actually won}"""
    out = {}
    for s in seasons[year]["slots"]:
        p = exact_probs(runs[run][str(year)][key(s)]["final"])
        out[key(s)] = -math.log(p[s["won"]] / sum(p))
    return out


def mean_loss(run, years):
    vals = [v for y in years for v in slot_loss(run, y).values()]
    return sum(vals) / len(vals)


def compare(a, b, years, n=4000, seed=7):
    """Is run a better than run b? Resamples whole regions (a region's 16 results hang together)."""
    blocks = []
    for y in years:
        la, lb = slot_loss(a, y), slot_loss(b, y)
        by_region = defaultdict(float)
        for s in seasons[y]["slots"]:
            by_region[s["region"]] += la[key(s)] - lb[key(s)]
        blocks += list(by_region.values())
    rng = random.Random(seed)
    per_slot = len(blocks) * 16
    sims = sorted(sum(rng.choice(blocks) for _ in blocks) / per_slot for _ in range(n))
    return sum(blocks) / per_slot, sims[int(0.05 * n)], sims[int(0.95 * n)], sum(1 for v in sims if v < 0) / n


def round_loss(run, years, source="final"):
    """Log loss per game played, by round: each team that played the round, on whether it won."""
    tot, cnt = [0.0] * 6, [0] * 6
    for y in years:
        for s in seasons[y]["slots"]:
            reach = [1.0] + list(runs[run][str(y)][key(s)][source])
            for r in range(6):
                if s["won"] < r:
                    break
                c = min(1 - FLOOR, max(FLOOR, reach[r + 1] / reach[r] if reach[r] > 0 else 0.0))
                tot[r] += -math.log(c if s["won"] > r else 1 - c)
                cnt[r] += 1
    return [t / c for t, c in zip(tot, cnt)], cnt


def value(run, year, room, slot):
    r = seasons[year]["rooms"][room]
    reach = runs[run][str(year)][key(slot)]["final"]
    return sum(reach[i] * r["pot"] * r["payouts"][ROUNDS[i]] for i in range(6))


def paid_out(year, room, slot):
    """Round winnings only. Bonuses are left out: Jay's file does not record who got them."""
    r = seasons[year]["rooms"][room]
    return sum(r["pot"] * r["payouts"][ROUNDS[i]] for i in range(slot["won"]))


def money_slots(year):
    """Seeds 1-15. Most of a 16-seed's value is the blowout bonus, which is not modelled here."""
    return [s for s in seasons[year]["slots"] if s["seed"] < 16]


def auctions():
    return [(y, room) for y in sorted(seasons) for room in ("jay", "danny") if room in seasons[y]["rooms"]]


def band_table(run, which):
    rows = {b[2]: {"n": 0, "price": 0.0, "paid": 0.0, "won_years": 0, "years": 0} for b in BANDS}
    for y, room in which:
        per = {b[2]: [0.0, 0.0] for b in BANDS}
        for s in money_slots(y):
            price, v = s[room]["price"], value(run, y, room, s)
            ratio = price / v if v > 0 else 9e9
            label = next(b[2] for b in BANDS if b[0] < ratio <= b[1] or (b[0] == 0 and ratio == 0))
            rows[label]["n"] += 1
            rows[label]["price"] += price
            rows[label]["paid"] += paid_out(y, room, s)
            per[label][0] += price
            per[label][1] += paid_out(y, room, s)
        for label, (p, w) in per.items():
            if p > 0:
                rows[label]["years"] += 1
                rows[label]["won_years"] += w > p
    return rows


def under_max(run, which, limit=1.15):
    price = paid = n = 0
    wins = 0
    for y, room in which:
        p = w = 0.0
        for s in money_slots(y):
            v = value(run, y, room, s)
            if s[room]["price"] <= limit * v:
                p += s[room]["price"]; w += paid_out(y, room, s); n += 1
        price += p; paid += w; wins += w > p
    return n, price, paid, wins


def section(title):
    print("\n" + title + "\n" + "-" * len(title))


def main():
    print("\n".join(model["checks"]))
    past = [2022, 2023, 2024, 2025]
    allyrs = past + [2026]

    section("1. Final Four pairing the dashboard assumes vs the real bracket")
    for y, p in model["pairs"].items():
        print(f"{y}: real {p['real']}   dashboard {p['dashboard']}")

    section("2. How well each set of inputs predicted games won (log loss per team, lower is better)")
    labels = [
        ("seeds", "Seeds only"),
        ("ratings", "Pre-tournament ratings, no KenPom odds"),
        ("odds_noratings", "KenPom odds, no ratings"),
        ("shipped", "Dashboard as shipped: ratings + KenPom odds"),
        ("shipped_truepairs", "  ... with the real Final Four pairing"),
        ("shipped_noprofile", "  ... without the profile adjustments"),
        ("kp_r64", "  ... with KenPom used in the first round too"),
        ("kp100_noprofile_truepairs", "KenPom odds only, passed straight through"),
        ("kenpom_raw", "KenPom's own odds (no dashboard)"),
        ("ratings_table", "LEAK: end-of-season KenPom ratings, no odds"),
        ("shipped_table", "LEAK: end-of-season KenPom ratings + odds"),
    ]
    print(f"{'':52}" + "".join(f"{y:>8}" for y in allyrs) + f"{'22-25':>9}{'22-26':>8}")
    for run, label in labels:
        per = [mean_loss(run, [y]) for y in allyrs]
        print(f"{label:52}" + "".join(f"{v:8.3f}" for v in per) + f"{mean_loss(run, past):9.3f}{mean_loss(run, allyrs):8.3f}")
    print("(2026 'end-of-season' rows use the 2026 KenPom table, which is pre-tournament: no leak that year.)")

    section("3. Head to head (difference in log loss per team; negative = first is better)")
    pairs = [
        ("shipped", "seeds", allyrs), ("shipped", "ratings", allyrs), ("shipped", "kenpom_raw", allyrs),
        ("shipped_truepairs", "shipped", allyrs), ("shipped_noprofile", "shipped", allyrs),
        ("kp_r64", "shipped", allyrs), ("kp100_noprofile_truepairs", "shipped_truepairs", allyrs),
        ("ratings_table", "ratings", past), ("shipped_table", "shipped", past),
    ]
    for a, b, yrs in pairs:
        d, lo, hi, share = compare(a, b, yrs)
        print(f"{a:28} vs {b:20} {yrs[0]}-{yrs[-1]}: {d:+.4f}  (90% range {lo:+.4f} to {hi:+.4f}; first better in {share:.0%} of resamples)")

    section("4. Log loss per game by round")
    print(f"{'':52}" + "".join(f"{r:>10}" for r in ["R64", "R32", "S16", "E8", "F4", "Final"]))
    for run, label, src, yrs in [
        ("ratings", "Ratings model alone, pre-tournament ratings", "bracket", allyrs),
        ("kenpom_raw", "KenPom's own odds", "final", allyrs),
        ("shipped", "Dashboard as shipped", "final", allyrs),
        ("shipped_truepairs", "  ... with the real Final Four pairing", "final", allyrs),
        ("ratings_table", "LEAK 2022-25: end-of-season ratings model", "bracket", past),
        ("kenpom_raw", "KenPom's own odds, 2022-25 only", "final", past),
        ("ratings", "Ratings model alone, 2022-25 only", "bracket", past),
    ]:
        ll, cnt = round_loss(run, yrs, src)
        print(f"{label:52}" + "".join(f"{v:10.3f}" for v in ll))
    print("games scored per round (team-games):", round_loss("shipped", allyrs)[1])

    section("5. KenPom weight (same weight every round, no profile adjustments): log loss per team")
    for w in ["0", "0.25", "0.5", "0.75", "0.9"]:
        print(f"weight {w:>4}: 2022-25 {mean_loss('kpw_' + w, past):.3f}   2022-26 {mean_loss('kpw_' + w, allyrs):.3f}")
    print(f"weight    1: 2022-25 {mean_loss('kp100_noprofile', past):.3f}   2022-26 {mean_loss('kp100_noprofile', allyrs):.3f}")

    section("6. Weight on the opponent-by-opponent model, ratings only: log loss per team")
    for bw in ["0", "0.4", "0.6", "0.8", "1"]:
        print(f"weight {bw:>3}: 2022-25 {mean_loss('ratings_bw_' + bw, past):.3f}   2022-26 {mean_loss('ratings_bw_' + bw, allyrs):.3f}")

    section("7. What the rooms' buys returned, by price as a share of the dashboard's value")
    print("Value = round winnings the model expected at the final pot. Returns are round winnings over price.")
    print("Seeds 1-15 only: most of a 16-seed's value is the blowout bonus, which is not modelled here.")
    which = auctions()
    print("auctions:", ", ".join(f"{room} {y}" for y, room in which))
    for run, label in [("seeds", "Seeds only"), ("ratings", "Pre-tournament ratings"), ("shipped", "Dashboard as shipped (ratings + KenPom odds)"), ("kenpom_raw", "KenPom's own odds")]:
        print(f"\n{label}")
        for room in ("jay", "danny", None):
            sub = [a for a in which if room is None or a[1] == room]
            rows = band_table(run, sub)
            name = room or "both"
            for b in BANDS:
                r = rows[b[2]]
                ret = r["paid"] / r["price"] - 1 if r["price"] else float("nan")
                print(f"  {name:6} {b[2]:26} {r['n']:4} teams  ${r['price']:>8,.0f} paid  return {ret:+6.1%}  (made money in {r['won_years']} of {r['years']} auctions)")

    section("8. Buying every team sold at or under the max bid (115% of value)")
    for run, label in [("seeds", "Seeds only"), ("ratings", "Pre-tournament ratings"), ("odds_noratings", "KenPom odds, no ratings"), ("shipped", "Dashboard as shipped"), ("shipped_truepairs", "  ... real Final Four pairing"), ("kenpom_raw", "KenPom's own odds")]:
        parts = []
        for room in ("jay", "danny"):
            sub = [a for a in which if a[1] == room]
            n, price, paid, wins = under_max(run, sub)
            parts.append(f"{room}: {n} teams, return {paid / price - 1:+6.1%}, up in {wins} of {len(sub)}")
        print(f"{label:34} " + "   ".join(parts))
    base = []
    for room in ("jay", "danny"):
        sub = [a for a in which if a[1] == room]
        price = sum(s[room]["price"] for y, _ in sub for s in money_slots(y))
        paid = sum(paid_out(y, room, s) for y, _ in sub for s in money_slots(y))
        base.append(f"{room}: {paid / price - 1:+.1%}")
    print("For reference, buying every team seeded 1-15 (round winnings only): " + "   ".join(base))

    section("12. Cheapest third vs dearest third of each auction, by price as a share of value")
    print("Within each auction the 60 teams seeded 1-15 are ranked by price / value and split in three.")
    for run, label in [("seeds", "Seeds only"), ("ratings", "Pre-tournament ratings"), ("odds_noratings", "KenPom odds, no ratings"), ("shipped", "Dashboard as shipped"), ("kenpom_raw", "KenPom's own odds")]:
        tot = [[0.0, 0.0] for _ in range(3)]
        ahead = 0
        for y, room in which:
            ranked = sorted(money_slots(y), key=lambda s: s[room]["price"] / max(value(run, y, room, s), 1e-9))
            per = []
            for t in range(3):
                part = ranked[t * 20:(t + 1) * 20]
                price, paid = sum(s[room]["price"] for s in part), sum(paid_out(y, room, s) for s in part)
                tot[t][0] += price; tot[t][1] += paid
                per.append(paid / price - 1)
            ahead += per[0] > per[2]
        r = [w / p - 1 for p, w in tot]
        print(f"{label:28} cheapest {r[0]:+6.1%}   middle {r[1]:+6.1%}   dearest {r[2]:+6.1%}   cheapest beat dearest in {ahead} of {len(which)} auctions")

    section("10. Games won by seed group, 2022-2026: expected under each source vs actual")
    groups = [(1, 2), (3, 6), (7, 10), (11, 16)]
    print(f"{'seeds':8}{'teams':>7}{'actual':>9}{'seeds only':>12}{'ratings':>10}{'shipped':>10}{'KenPom':>9}")
    for lo, hi in groups:
        sl = [(y, s) for y in allyrs for s in seasons[y]["slots"] if lo <= s["seed"] <= hi]
        exp = lambda run: sum(sum(runs[run][str(y)][key(s)]["final"]) for y, s in sl)
        print(f"{f'{lo}-{hi}':8}{len(sl):7}{sum(s['won'] for _, s in sl):9}{exp('seeds'):12.1f}{exp('ratings'):10.1f}{exp('shipped'):10.1f}{exp('kenpom_raw'):9.1f}")

    section("11. How far the wrong Final Four pairing moves a team's value (round winnings, Jay's rules)")
    for y in allyrs:
        if "jay" not in seasons[y]["rooms"]:
            continue
        moves = []
        for s in seasons[y]["slots"]:
            a, b = value("shipped", y, "jay", s), value("shipped_truepairs", y, "jay", s)
            if b >= 50:
                moves.append((a / b - 1, s["seed"]))
        moves.sort()
        big = sum(1 for m, _ in moves if abs(m) >= 0.05)
        print(f"  {y}: teams worth $50+: {len(moves)}; value off by 5% or more for {big}; range {moves[0][0]:+.0%} ({moves[0][1]}-seed) to {moves[-1][0]:+.0%} ({moves[-1][1]}-seed)")

    section("9. 2026: the repository's teams file vs corrected inputs (Jay's room, final pot)")
    y = 2026
    for s in seasons[y]["slots"]:
        if len(s["members"]) == 2:
            repo = sum(runs["repo_file"]["2026"][key(s)]["final"][i] * seasons[y]["rooms"]["jay"]["pot"] * seasons[y]["rooms"]["jay"]["payouts"][ROUNDS[i]] for i in range(6))
            fixed = value("shipped_table", y, "jay", s)
            print(f"  First Four slot, {s['seed']}-seed {s['region']}: value ${repo:.0f} with the file as is, ${fixed:.0f} with both teams' odds added; sold for ${s['jay']['price']:.0f}")
    print(f"  log loss per team, 2026: file as is {mean_loss('repo_file', [y]):.3f}; odds added {mean_loss('shipped_table', [y]):.3f}")


if __name__ == "__main__":
    main()
