# 🏀 Calcutta Auction Dashboard

A real-time analytics dashboard for NCAA March Madness Calcutta auctions. Combines KenPom ratings, Vegas futures odds, and historical auction data into a live decision-support tool that tells you exactly what every team is worth — and updates as the auction happens.

Built to run alongside [AuctionPro.co](https://www.auctionpro.co) with a live data feed, or standalone with manual entry.

---

## Quick Start

1. **Double-click** `calcutta_dashboard.html` to open in your browser
2. Click **Load Sample Auction** to explore with demo data
3. Browse teams, check EVs, and click the **❓ Help** button for guided tooltips

For a real auction, see [Full Setup](#full-setup-for-a-real-auction) below.

---

## Files

| File | Purpose |
|------|---------|
| `calcutta_dashboard.html` | The dashboard — double-click to run, no install needed. **Generated — do not edit by hand** |
| `calcutta_dashboard.jsx` | **The source.** Edit this, then run `python scripts/build_dashboard.py` to rebuild the HTML |
| `calcutta_dashboard.template.html` | HTML shell the build script wraps around the source |
| `build_dashboard.py` | Build script: puts the JSX into the template and writes calcutta_dashboard.html |
| `build_teams_csv.py` | Data scraper — pulls ratings, odds, and probabilities automatically |
| `auctionpro_scraper.js` | Live feed — paste into AuctionPro console for real-time sync |
| `bracket_template.csv` | Template for 64-team bracket (fill in after Selection Sunday) |
| `config_template.csv` | Template for your group's payout structure |
| `teams_template.csv` | Example teams.csv showing all columns |
| `kenpom_probs_template.csv` | Template for manual KenPom tournament probabilities |
| `history_template.csv` | Template for past auction results |
| `scripts/backtest/` | Backtest: runs the dashboard's model on past seasons and scores it (see [Backtest](#backtest-20222026)) |
| `tests/` | Tests for the model and the data builder: `node --test tests/*.test.js` and `python -m unittest discover tests` |

---

## Full Setup for a Real Auction

### Timeline

| When | What to do |
|------|-----------|
| **Pre-Selection Sunday** | Buy KenPom subscription (~$25/yr). Sign up for The Odds API (free). |
| **Selection Sunday** | Fill in `bracket.csv` with 64 teams, seeds, regions (15 min). |
| **Selection Sunday evening** | Run `build_teams_csv.py` to pull all data (2 min). |
| **Day before auction** | Fill in `config.csv` with your group's payout rules. Upload history.csv if available. |
| **Auction night** | Open dashboard + AuctionPro, paste scraper, dominate. |

### Step 1: Install dependencies

```powershell
pip install requests
```

### Step 2: Fill in bracket.csv

After Selection Sunday, fill in 64 rows with team name, seed (1-16), and region (4 regions):

```csv
name,seed,region
Houston,1,South
Duke,2,East
...
```

- **First Four** — A First Four pair is one row, the two names joined with a slash: `Texas/NC State`. It is sold as one team.
- **Region order** — List the regions so that the first two meet in the Final Four and the last two meet in the other semi-final. The data builder keeps this order in teams.csv. It only matters when no KenPom round odds are loaded: with them, the dashboard reads the pairing from the odds.

### Step 3: Run the data builder

```powershell
# KenPom + Vegas (recommended)
$env:ODDS_API_KEY = "your_key"
$env:KENPOM_API_KEY = "your_key"
python build_teams_csv.py --no-torvik

# With Barttorvik cross-check (optional)
$env:ODDS_API_KEY = "your_key"
$env:KENPOM_API_KEY = "your_key"
python build_teams_csv.py

# See all options
python build_teams_csv.py --help
```

### Step 4: Fill in config.csv

One row with your group's payout structure:

```csv
pot_size,payout_r64,payout_r32,payout_s16,payout_e8,payout_f4,payout_champ,bonus_womens_champ,bonus_biggest_blowout,bonus_heartbreaker
12200,0.0075,0.0134375,0.0225,0.035,0.0525,0.07,0.01,0.02,0.02
```

Payouts can be written either way, and the dashboard works out which you used:

- **Per winning team** (as above) — the share of the pot each winner of that round gets. `payout_r64` of `0.0075` means every first-round winner gets 0.75% of the pot. Across the field, Σ payout × winners in the round (32, 16, 8, 4, 2, 1) plus the bonuses should come to 100%: above, 95% in rounds + 5% in bonuses.
- **Per round** — the share of the pot the whole round pays, split among that round's winners. `payout_r64` of `0.24` means the 32 first-round winners share 24% of the pot.

The Pot Tracker shows the total the rules pay out (rounds + bonuses) so you can check it reads 100%. If the round payouts alone already add up to 100% and there are bonuses as well, in either format, the bonuses come off the top (rounds are scaled down to leave room for them). A config that pays out more than the pot is refused with a message, and one that pays out less than 85% of it loads with a warning, since that is usually a mistyped number.

An optional last column, `discount_caution`, turns on **room caution** for a group (`1` = on). See [Room caution](#room-caution) below.

### Step 5: Open the dashboard

Double-click `calcutta_dashboard.html`. Click **📄 Upload CSVs** and upload `teams.csv`, `config.csv`, and optionally `history.csv`.

### Step 6: Connect to AuctionPro (optional)

```powershell
# Start local server (needed for cross-origin communication)
cd C:\Users\YourName\Downloads
npx serve .
```

Open `http://localhost:3000/calcutta_dashboard.html` in one tab, your AuctionPro auction in another. Paste `auctionpro_scraper.js` into the AuctionPro console. Sales auto-populate in the dashboard.

---

## Data Sources

### teams.csv — One row per tournament team (64 rows)

| Column | Required | Source | Description |
|--------|----------|--------|-------------|
| `name` | ✅ | Selection Sunday | Team name (must match across all files) |
| `seed` | ✅ | Selection Sunday | Tournament seed (1–16) |
| `region` | ✅ | Selection Sunday | Bracket region (4 regions) |
| `rating` | ✅ | KenPom | AdjEM (Adjusted Efficiency Margin = AdjO − AdjD) |
| `adj_o` | optional | KenPom | Adjusted Offensive Efficiency (pts per 100 possessions) |
| `adj_d` | optional | KenPom | Adjusted Defensive Efficiency (lower = better) |
| `adj_o_rank` | optional | KenPom | National rank in AdjO (1 = best offense) |
| `adj_d_rank` | optional | KenPom | National rank in AdjD (1 = best defense) |
| `adj_t` | optional | KenPom | Adjusted Tempo (possessions per 40 min, median ~68) |
| `luck` | optional | KenPom | Luck rating (positive = lucky, negative = unlucky) |
| `vegas_odds` | optional | Sportsbooks | Championship futures in American format (+500 = 5-to-1) |
| `kenpom_r64` | optional | KenPom | Probability of winning R64 (reaching R32) |
| `kenpom_r32` | optional | KenPom | Probability of reaching Sweet 16 |
| `kenpom_s16` | optional | KenPom | Probability of reaching Elite 8 |
| `kenpom_e8` | optional | KenPom | Probability of reaching Final Four |
| `kenpom_f4` | optional | KenPom | Probability of reaching Championship |
| `kenpom_champ` | optional | KenPom | Probability of winning the championship |
| `womens_win_prob` | optional | Odds API | Probability school's women's team wins women's tournament |
| `torvik_rating` | optional | build_teams_csv.py | Barttorvik AdjEM — only used for source disagreement flagging |
| `kenpom_rating` | optional | build_teams_csv.py | KenPom AdjEM — only used for source disagreement flagging |
| `torvik_adj_o_rank` | optional | build_teams_csv.py | Barttorvik O rank — only used for source disagreement flagging |
| `kenpom_adj_o_rank` | optional | build_teams_csv.py | KenPom O rank — only used for source disagreement flagging |
| `torvik_adj_d_rank` | optional | build_teams_csv.py | Barttorvik D rank — only used for source disagreement flagging |
| `kenpom_adj_d_rank` | optional | build_teams_csv.py | KenPom D rank — only used for source disagreement flagging |

### What each data tier unlocks

| Data you provide | Features enabled |
|-----------------|-----------------|
| name + seed + region + rating | Bracket model, opponent-aware EV, tournament simulator |
| + adj_o_rank, adj_d_rank | Championship profile, balance/lopsided detection |
| + adj_t | Trapezoid of Excellence check |
| + luck | Luck discount / unlucky undervaluation boost |
| + vegas_odds | Vegas tab comparison, disagreement alerts (not blended into EV) |
| + kenpom_r64–champ | KenPom/bracket ensemble; the Final Four pairing is read from these odds |
| + womens_win_prob | Women's championship bonus EV |
| + torvik/kenpom raw values | Source disagreement flagging (optional cross-check) |
| + history.csv | Seed-level buy/avoid verdicts, price ranges, market bias |

---

## EV Model — How Expected Value is Calculated

### Stage 1: Two Probability Sources

Each team gets a probability of reaching each tournament round (R64 through Championship) from two sources:

**Source 1: Bracket-Adjusted Model** (from `rating`)
- Uses a logistic win probability function on AdjEM differences
- Knows the actual bracket path — a 5-seed facing a strong 4-seed in R32 gets different odds than one facing a weak 4-seed
- Falls back to pure historical seed rates if no ratings provided
- The seed rates come from every tournament from 1985 to 2025 (how often each seed won at least one game, two games, and so on), and add up to exactly one champion, two finalists, four Final Four teams, etc. A team with no rating gets one from its seed, fitted to how often each seed has actually beaten each other seed (a 5-seed beats a 12-seed about 65% of the time)

**Source 2: KenPom Round Probabilities** (from `kenpom_r64` through `kenpom_champ`)
- Cumulative P(reach each round) from KenPom's 1-million-simulation tournament model
- Already accounts for specific bracket path, tempo adjustments, and full predictive model
- Over 2022–2026 about as accurate as the ratings model on its own, not clearly better (see [Backtest](#backtest-20222026))
- **First Four slots need both teams' odds added together.** KenPom lists the two teams separately, each with its own chance of winning a first-round game; the slot's chance is the sum, in every round column. Entering one team's odds, or their average, leaves the slot at about half its value. The data builder adds them for a bracket row written `Team A/Team B`, and the dashboard shows **Check your KenPom odds** when the first-round column does not add up to 32 winners

Vegas odds are **not** blended into the EV calculation. They are displayed in the Vegas tab for comparison only.

### Ensemble Blending

When KenPom round probabilities are available, they are blended with the bracket model per round:

| Round | Blend |
|-------|-------|
| R64 | 100% bracket model (a tie with KenPom over 2022–2026: log loss 0.487 vs 0.491 per game) |
| R32 | 90% KenPom / 10% bracket |
| Sweet 16+ | 70% KenPom / 30% bracket |

When KenPom probs are not available, the bracket model is used alone.

### Backtest (2022–2026)

`scripts/backtest/` runs the dashboard's own model code on each past tournament with what was known beforehand: KenPom's pre-tournament round odds, pre-tournament ratings (Barttorvik's daily archive, as no pre-tournament KenPom ratings were kept for 2022–2025), and the two rooms' sales and payouts.

| Inputs | Log loss per team, 2022–2026 (lower is better) |
|--------|------|
| Seeds only | 1.077 |
| Pre-tournament ratings, no KenPom odds | 1.056 |
| Ratings + KenPom odds (the blend above) | 1.059 |
| KenPom's own odds, unblended | 1.065 |

- **What it shows** — Ratings and KenPom odds both beat seeds alone by a little; among themselves the three are within what five tournaments' noise allows. Nothing here justifies changing the blend, and nothing shows KenPom's odds adding accuracy on top of ratings
- **In the auctions** — Ranking each auction's teams by price as a share of value, the cheapest third beat the dearest third in 7 of 9 auctions with the blend (9 of 9 with ratings only, 5 of 9 with seeds only). Teams bought above 130% of value returned −57% and made money in none of the nine
- **Do not calibrate on end-of-season ratings** — A ratings table saved after the tournament already contains the tournament. On 2022–2025 it makes the ratings model score 1.041 instead of 1.093. Any ratings used to test the model must be dated before the first game
- **Limits** — Five tournaments and nine auctions that share them. Values are taken at the final pot, bonuses are left out, and 16-seeds are left out of the auction figures because most of their value is the blowout bonus
- **To rerun** — Put the KenPom files in `data/kenpom_history/` (not in the repository: it is paid subscriber data), then `python scripts/backtest/build_inputs.py`, `node scripts/backtest/run_model.js`, `python scripts/backtest/analyze.py`

### Stage 2: Profile Modifiers

Three checks that adjust deep-run probabilities based on team profile. These stack multiplicatively and concentrate in later rounds (Sweet 16 through Championship):

| Check | Input | Effect | Rationale |
|-------|-------|--------|-----------|
| 🏆 Championship Profile | adj_o_rank ≤ 25 AND adj_d_rank ≤ 25 | +12% (or −15% to −20% if missing) | 22/23 champions since 2002 had this |
| ⚖️ Balance | Both ranks ≤ 40, gap ≤ 20 | +5% | Can win shootouts AND grind-it-out games |
| 🎲 Lopsided | One rank ≤ 15, other > 60 | −12% | One-dimensional teams underperform in tournament |

Several other badges are **display-only** (no EV adjustment): 🍀 Lucky, 📐 Trapezoid, 🛡️ Elite Defense, ⬆️/⬇️ Over/Underseeded, 🔀 Source Disagreement. These are shown as context for bidding decisions but don't change the math — KenPom probs already capture most of these signals.

### Stage 3: Round EVs

For each round:
```
roundEV = P(reach round) × pot × payoutFraction
```

### Stage 4: Bonus EVs

**Women's Championship Bonus** (`bonus_womens_champ`)
```
womensEV = womens_win_prob × pot × bonus_fraction
```
Only schools with women's tournament contenders get non-zero values.

**Biggest Blowout Bonus** (`bonus_biggest_blowout`)
This is a **consolation prize** — it goes to the team that **LOSES** by the largest margin in Round of 64.

Each first-round game's margin is modelled as normal: the expected margin comes from the rating gap when both teams have ratings (0.76 points per rating point, fitted to 2021–2026 games), otherwise from that seed matchup's history (1985–2026), with the spread real games show (about 11–12 points). A team gets the bonus when it loses and its margin of defeat beats every other game's.

- A 16-seed got this bonus in 29 of 41 tournaments (71%); the model gives the four 16-seeds about 70%
- With ratings, the weakest 16-seed against the strongest 1-seed is the favourite: in 2026 Prairie View A&M/Lehigh was valued at about $48 of a $244 bonus (Jay's room), and won it
- Counted this way, 16-seeds sell for about what they are worth in both rooms; 13–15 seeds are the overpriced long shots

**Heartbreaker Bonus** (`bonus_heartbreaker`)
Paid to a team knocked out by a buzzer-beater, split if there are several. Both groups have paid it about once a tournament since adding it. For each round the model takes the chance a team loses that game by 3 points or fewer (about 11 such games a tournament), scales that to one buzzer-beater a tournament, and allows for years with none. It is worth only a few dollars per team, so it barely moves any bid.

### Stage 5: Final EV

```
totalEV = sum(roundEVs) + womensEV + blowoutEV + heartbreakerEV
maxBid  = totalEV × 1.15   (the walk-away price; see "Max bid" below)
```

---

## Dashboard Features

### Setup & Data Input
- **CSV Upload mode** — Upload teams.csv, config.csv, history.csv via file pickers
- **JSON Input mode** — Paste bracket JSON directly
- **Sample Auction** — Pre-loaded with 31 teams sold, 6 in portfolio, Vegas odds
- **State Persistence** — All data saves to localStorage. Browser crash = no data loss.

### Team Analysis (per team)
- **Expected Value** — Dollar EV from ensemble model
- **Max Bid** — EV × 115%, the walk-away price (see below)
- **Win Championship %** — Blended title probability
- **Breakeven Round** — Minimum round to recover purchase price, with probability
- **Bonus EV** — Women's champion, blowout consolation and heartbreaker breakdown
- **Round-by-Round Probabilities** — Bar chart with cumulative payout at each round
- **KenPom Profile Badges** — Championship profile, trapezoid, balance, luck, disagreement
- **Net Profile Adjustment** — Shows exact % impact on deep-run probability

### Verdict System
- **Color-coded verdict bar** — GREAT VALUE / GOOD VALUE / FAIR PRICE / FULL PRICE / OVER YOUR MAX / TOO RICH
- **Visual position indicator** — Shows bid position between $0, EV, and max bid

### Max bid (walk-away price)
- **What it is** — 115% of a team's EV. The header shows it as **MAX**: green while the bid is at or under EV, yellow from EV up to the max, red past it (**OVER YOUR NUMBER**). The verdict reads FAIR PRICE up to EV, FULL PRICE from EV to the max, then OVER YOUR MAX
- **Why 115%** — Each 2022–2026 auction in both rooms was replayed in 300 random sale orders, using the value the dashboard would have shown when each team sold (pot projected from last year's pot and the sales so far, bonuses included) and the payouts actually made. Teams bought at or under 115% of that value returned +10% in Jay's room and +18% in Danny's, and that group made money in 7 of the 8 auctions. Teams bought at 115–130% about broke even (+7%, −2%). Teams bought above 130% lost about half their price (−45%, −57%). The old max, 85% of EV, would have skipped the 85–115% band, which returned +15% (Jay) and +11% (Danny)
- **It is a ceiling** — About 36 to 40 of the 64 teams a year sell at or under it. Opening bids and the price assumed for suggestions still start from 85% of EV
- **Early in the auction the max is soft** — The max scales with the pot, and the pot is a projection until teams sell. The line under MAX shows the 90% range (for example `pot ±42% → max $125–$309`) and turns amber while that range is wider than the 15% margin. In the same replays the pot shown was within 15% of the final in 73% of cases after 4 sales, 92% after 10, 97% after 16 and 99% after 20. In Danny's 2026 auction the pot started at $11,000 and finished at $7,671: for the first eight sales every value on screen was 17–43% too high
- **The pot a bid needs** — With a bid entered and the pot still unsettled, a line under MAX reads `bid needs a $8,801+ pot · room hit that 1 of 3 yrs`: the final pot at which that bid is exactly the max, and how often the room's past pots reached it. Green means the bid is fine even at the low end of the pot's range, amber that it depends on the pot, red that it is over even at the high end. A blanket rule of holding back early was tested and not adopted: basing early maxes on a pessimistic pot cut buys in the first 10 sales from about 5 to 3 per auction, the teams it skipped returned +13%, and the whole-auction return stayed at +12%
- **Limits** — Eight auctions, and the 115% line was chosen after looking at them. The returns by band move a lot from year to year

### Portfolio Management
- **My Teams list** — All purchased teams with paid price, edge, and +/− display
- **Portfolio EV** — Combined expected value of all your teams
- **Total Invested** — Running total of spend
- **Budget tracking** — Set budget, see remaining
- **Unsell button** — Remove any sale (not just the last one)
- **Claim as mine** — Mark any sold team as yours after the fact

### Live Auction Feed (AuctionPro Integration)
- **Real-time sale detection** — Polls AuctionPro API every 3 seconds
- **Live bid tracking** — Polls current_item.json every 2 seconds
- **Auto-record sales** — Sold teams auto-populate with price and buyer
- **Auto-detect your purchases** — Uses your AuctionPro user ID
- **LIVE badge** — Green indicator showing currently-auctioned team + current bid
- **Click to follow** — Click LIVE badge to jump to current auction item
- **Smart auto-follow** — Only updates your view when you're watching the live team. If you're scouting a future team, it won't interrupt you.
- **Initial sync** — Catches up on all sales that happened before you connected
- **Cross-origin support** — Works between auctionpro.co and localhost via postMessage

### Pot Projection
- **Collected ÷ expected share sold** — If the teams sold so far were expected to bring in 40% of the pot and brought in $4,000, the pot is heading for about $10,000. A team's expected share is mostly its share of the field's EV, with a small allowance for long shots selling above theirs
- **Starting estimate fades out** — Early on the projection leans on `pot_size` from config; by a dozen or so sales it is driven by the auction
- **Typical error and 90% range** — Both shrink as more of the field sells
- **Lock the pot** — Type a pot size and press Lock to use your number for every EV, max bid and simulation; Unlock returns to the projection
- **Projected vs Base** — Shows HOT/COLD/ON TRACK relative to initial estimate
- **Starting pot check** — With a history file loaded, the Pot Tracker lists the room's past pots. If `pot_size` is more than 15% above the *cautious start* (the lower of last year's pot and the average of the last three), a banner offers **Start at** that figure or **Keep** yours. Nothing predicts a room's pot well beforehand: last year's pot and the three-year average both miss by 40–50% in a typical year. But across eight past auctions the cautious start was never more than 15% too high, while last year's pot was once, by 39% (Danny 2026: started near $11,000, finished at $7,671, cautious start $6,999). Starting low costs little, because the projection rises as soon as teams sell above it

### Room Caution
For a room whose prices have been a better guide than a discount. It is off by default, on for a group whose `config.csv` has `discount_caution` set to `1`, and can be switched in the Pot Tracker.

- **What it does** — When a team's price is at or under 80% of what the room has usually paid for that seed (from the history file, scaled to the current pot), the dashboard shows **ROOM IS PASSING** instead of a value verdict, **GOING CHEAP** instead of a steal alert, and a caution note on the bidding strategy. Max bid stays a ceiling
- **Room price** — With a history file loaded, the verdict bar always shows the bid as a share of the room's usual price for the seed, whether caution is on or not
- **Why** — In Jay's six auctions (2021–2026), teams sold at or under 80% of the room's usual price for their seed lost money every year: 114 teams, about −21% overall (−15%, −6%, −26%, −6%, −36%, −42%). Same-seed teams picked at random lose money in all six years about 6% of the time, and do this badly overall about 18% of the time, so this is suggestive rather than proven. In Danny's 2023–2026 auctions the same teams returned +15%, so it is off there
- **Limits** — It needs a history file, and "usual price" assumes payout rules like the history years. It does not find bargains; it stops the dashboard calling a discounted team one

### Suggestions Engine
- **Multi-factor scoring** — Ranks unsold teams by:
  1. EV per dollar at the target price (EV × 0.85, the price assumed when no bid is entered)
  2. Region diversification (penalizes concentration)
  3. Portfolio hedge value (MC simulation of marginal P(profit) impact)
  4. Market bias (live auction + historical seed pricing patterns)
  5. Vegas signal bonus (when Vegas sees more upside than model)
  6. KenPom profile bonus/penalty (champ profile, trapezoid, luck, lopsided)
- **Smart tags** — NEW RGN, VEGAS ↑, HIGH EV, P(+) ↑, FLOOR ↑, BARGAIN, HEDGE ✓, 🏆 CHAMP, 📐 TRAP, 🎲 LOPSIDED, 🍀 LUCKY, 🔀 DISAGREE

### Budget Optimizer
- **Greedy knapsack** — Given remaining budget, finds the set of teams with the most EV per dollar of *expected price* (this auction's seed pricing once some of the seed has sold, else the likely price below, else the target price)
- **Region diversification** — Penalizes 2+ teams in same region
- **Value floor** — Skips teams expected to sell at or above their EV

### Likely Selling Price
- **What it is** — The price a team is expected to go for: an even geometric mix of what the room usually pays for its seed and the model's value. With no history file it is the model's value
- **Why the mix** — Rooms pay more for the better team within a seed, so the seed average alone misses. Over every 2021–2026 sale, the typical miss was 23% (Jay) and 25% (Danny) with the seed average alone, 19% and 21% with the mix
- **Shows total cost, total EV, remaining budget**
- **No school premium** — A school's past premium over its seed's usual price is no longer applied. It carries over weakly (schools 20% or more above their seed's price were typically 2–7% above it the next time) and the guess was no more accurate with it. The cheat sheet still lists past prices by school as history

### Bidding Strategy Card
- **Reads the room's own prices** — With a history file loaded, each card says what this room has usually paid for the seed at the current pot, the team's value, and the price it is likely to go for. The card is **VALUE** when that likely price is 90% of value or less, **FAIR** up to the max bid, and **PATIENCE** when the room usually pays more than your max. Without a history file it says so and falls back to a standard card
- **What it replaced** — Fixed claims by seed that did not hold up against the 2021–2026 sales. "Seeds 6–9 sell 24–31% below fair value" (they sold at 93% of value in Jay's room and 103% in Danny's), "seeds 3–5 sell 15–24% below" (99% and 101%), and "16-seeds sell for 20x fair value" (96% and 83%, and they returned +38% and +59% once the blowout bonus is counted). 16-seeds are no longer marked PASS; their card notes that most of the value is the blowout bonus
- **Opening bids** — Unchanged: the same fraction of value by seed band as before
- **Signals removed** — Three signals were tested and dropped from the advice. *Loyal bidder*: named for 13 teams across both rooms, and that person bought the team once. *Returning team*: over 15 tournaments, returning teams won 0.01 games more than the model expected and new teams 0.02 fewer. *Name tax / stealth*: see "No school premium" above. A team's rating trend over the four weeks before Selection Sunday was also tested (16 tournaments) and showed no link to results, so it was not added

### Impact Tab (What-If Analysis)
- **Before/After portfolio comparison** — Shows how buying the current team would change:
  - P(profit), P10, P25, median, P75, P90
  - Max loss, max profit
  - Portfolio distribution shift
- **Profit distribution histograms** — Side-by-side "Before" vs "After"
- **Verdict** — Whether buying improves or hurts the portfolio

### Vegas / Ensemble Tab
- **All probability sources** — Bracket Model, KenPom, Vegas side-by-side
- **Ensemble result** — Final blended probability with weighting explanation
- **Vegas adjustment explanation** — Why later rounds absorb more of the shift
- **Disagreement table** — All teams where model vs Vegas diverge significantly

### Cheatsheet Tab
- **Region difficulty** — Bar chart ranking regions by total EV (EASIEST → HARDEST)
- **Value by seed** — Table with avg EV, max bid, win %, unsold count per seed line
- **Historical price ranges** — From your group's history.csv
- **P(profit) by seed** — Historical win rate per seed
- **Buy/Avoid verdicts** — Based on historical profitability
- **Vegas value picks** — Unsold teams where Vegas sees more upside
- **KenPom profiles summary** — All champ profile, trapezoid, lucky, lopsided, disagreement teams

### Bracket Tab
- **Visual bracket** — 4 regions × 8 first-round matchups
- **Color-coded teams** — Green (yours), dark (sold by others), darker (available)
- **Sold prices / EV display** — Shows price for sold, EV for unsold
- **Regional conflict warnings** — Flags when you own 2+ teams that could face each other in Elite 8
- **Click to select** — Click any team to jump to its analysis

### Steal Alerts
- **Flash notification** — When any team sells for <60% of its EV
- **Green (yours) / Red (someone else)** — Different styling for your steals vs missed ones
- **Auto-dismiss** — 8 seconds, or click to dismiss
- **Persists across refresh** — Saved to localStorage

### Keyboard Shortcuts
- `/` or `Ctrl+K` — Focus search
- `B` — Focus bid input
- `S` — Record sale
- `M` — Record as mine
- `Z` — Undo last sale
- `↑↓` — Navigate team list
- `1-6` — Switch tabs
- `Enter` — Record sale (in bid input)
- `Shift+Enter` — Record as "I bought this"
- `Escape` — Clear search, blur inputs

### Help Mode
- **Toggle button** — ❓ Help in top bar
- **Hover tooltips** — 28+ elements with plain-English explanations
- **Dashed purple outlines** — Shows which elements have help text
- **Banner with turn-off button**

### CSV Export
- **Full data dump** — Team, Seed, Region, EV, MaxBid, Sold Price, My Team, Edge, Win%, P(profit)
- **Profile flags** — Champ Profile, Trapezoid, Balanced, Lopsided, Lucky, Profile Adj columns
- **Downloads as timestamped file** — `calcutta_YYYY-MM-DD.csv`

---

## Data Builder (build_teams_csv.py)

### Sources

| Source | Cost | What it provides |
|--------|------|-----------------|
| KenPom API | ~$25/year | AdjO, AdjD, AdjT, AdjEM, Luck, Tournament Probabilities — **primary source** |
| The Odds API | Free (500 req/mo) | Men's + Women's championship futures odds |
| KenPom probs CSV | Manual (with subscription) | Tournament round probabilities (fallback if no API) |
| Barttorvik (T-Rank) | Free | AdjO, AdjD, AdjT, AdjEM, Luck — **optional**, used only for cross-checking KenPom |

### CLI Flags

| Flag | Effect |
|------|--------|
| `--no-torvik` | Skip Barttorvik (recommended — KenPom alone is sufficient) |
| `--no-kenpom` | Skip KenPom API (falls back to Barttorvik only) |
| `--no-vegas` | Skip all Vegas odds |
| `--no-womens` | Skip women's championship odds |
| `--kenpom-key KEY` | KenPom API key (or `KENPOM_API_KEY` env var) |
| `--odds-key KEY` | The Odds API key (or `ODDS_API_KEY` env var) |
| `--year YEAR` | Season year (default: 2026) |
| `--bracket PATH` | Custom bracket CSV path |
| `--output PATH` | Custom output CSV path |

### Blending (optional)

If you also enable Barttorvik (`--no-torvik` is NOT set), the script averages KenPom and Barttorvik numeric stats (AdjO, AdjD, AdjT, AdjEM, ranks). KenPom luck is preferred when available. A `rating_source` column indicates `both`, `torvik`, or `kenpom` for each team. **This is entirely optional** — KenPom alone is the recommended setup.

### Disagreement Detection (optional)

When both Barttorvik and KenPom are present and disagree significantly (AdjEM gap ≥ 3.0 points, rank gap ≥ 20 spots), the script:
1. Prints a formatted table showing both values and the gap
2. Writes raw per-source values to the CSV (`torvik_rating`, `kenpom_rating`, etc.)
3. The dashboard flags these teams with a 🔀 badge

---

## AuctionPro Live Feed (auctionpro_scraper.js)

### How It Works

1. Paste the script into the AuctionPro browser console
2. It auto-detects your auction ID, auth token, and user ID from cookies
3. Polls `/api/auctions/{id}/items.json` every 3 seconds for completed sales
4. Polls `/api/auctions/{id}/current_item.json` every 2 seconds for live bids
5. Sends data to the dashboard via `postMessage` (cross-origin) and `BroadcastChannel` (same-origin)

### Messages Sent

| Type | When | Data |
|------|------|------|
| `sale` | Team sells | team, price, buyer, isMine |
| `live_item` | New team comes up | team, rank, order |
| `live_bid` | Someone bids | team, amount, bidder, isMine |
| `ping` | Every 5 seconds | (heartbeat) |

### Team names that don't match

Feed names are matched to your bracket by exact name, then common variants ("Duke Blue Devils", "Michigan State", "St. John's (NY)"). A name that matches no team is not recorded as a sale. It appears in a banner at the top of the dashboard where you pick the right team; the choice is remembered for the rest of the auction.

### Console Commands

```js
calcuttaStatus()                    // Print all sales in a table
calcuttaSale("Houston", 1200)       // Manual sale entry
calcuttaSale("Duke", 95, true)      // Manual entry (your purchase)
calcuttaStop()                      // Stop polling
```

### Requirements

- Dashboard must be served on localhost (`npx serve .`), not opened as `file://`
- AuctionPro page must be open and logged in
- Chrome recommended (for console paste and BroadcastChannel support)

---

## State Persistence

Everything saves to localStorage automatically. If your browser crashes during the auction, reopen the dashboard and you're exactly where you left off.

| State | Persists? |
|-------|-----------|
| Bracket data | ✅ |
| All sold teams (with insertion order = undo stack) | ✅ |
| Your portfolio | ✅ |
| Pot override | ✅ |
| Budget | ✅ |
| History CSV | ✅ |
| Steal alerts | ✅ |
| Search filter | ✅ |
| Selected team | ✅ |
| Active tab | ✅ |
| Current bid input | ✅ |

---

## Architecture

The dashboard is a single-file React app rendered via Babel in the browser. No server, no dependencies beyond CDN-hosted React and Babel.

**Source of truth:** `dashboard/calcutta_dashboard.jsx`. The HTML is generated by `python scripts/build_dashboard.py`, which puts the JSX into `calcutta_dashboard.template.html`. Never edit the HTML directly; it is overwritten on every build. (The two files used to be kept in step by hand and drifted apart.)

**Final Four pairing:** which regions meet in the Final Four comes from the KenPom round odds when they are loaded (the two regions in one half have chances of reaching the final that add up to 1), otherwise from the order teams.csv lists the regions in. It used to follow the alphabetical order of the 1-seeds' names, which matched the real bracket in none of the 2022–2026 tournaments; the effect on any team's value was 5% at most.

**One winner per game:** each team's round probabilities are normalized across the field so every game, region and the title has exactly one winner (32 first-round winners … one champion). Without this the field's EV came to well over the pot and every max bid was inflated.

All computation happens client-side:
- Monte Carlo tournament simulation (5,000 sims)
- Pot projection (ratio of collected to expected share sold, combined with a Normal prior)
- Portfolio profit distribution (full MC with correlated tournament outcomes). Bonuses are drawn in each simulated tournament: the blowout goes to one first-round loser (weighted so each team keeps its blowout odds) and the women's title to one school (from the women's odds); the heartbreaker, a few dollars a team at most, is added at its expected value. Bonuses are paid on current-auction positions only, since a previous auction's portfolio file has no bonus rules
- Ensemble probability blending (3 sources × 6 rounds × 64 teams)

The AuctionPro scraper is a plain JavaScript IIFE that runs in the browser console and communicates via the standard Web APIs (`postMessage`, `BroadcastChannel`, `fetch`).
