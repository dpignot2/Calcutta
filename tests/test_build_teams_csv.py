"""Run with: python -m unittest discover tests"""
import contextlib
import csv
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_teams_csv", ROOT / "scripts" / "build_teams_csv.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

ODDS = {
    "Alpha": [0.20, 0.06, 0.02, 0.004, 0.001, 0.0002],
    "Beta": [0.22, 0.07, 0.03, 0.006, 0.002, 0.0004],
    "Gamma": [0.98, 0.80, 0.60, 0.40, 0.25, 0.15],
}


class FirstFourOdds(unittest.TestCase):
    def test_first_four_slot_gets_both_teams_odds_added_together(self):
        with contextlib.redirect_stdout(io.StringIO()):
            probs = builder.slot_kenpom_probs("Alpha/Beta", ODDS)
        for got, a, b in zip(probs, ODDS["Alpha"], ODDS["Beta"]):
            self.assertAlmostEqual(got, a + b)

    def test_single_team_keeps_its_own_odds(self):
        self.assertEqual(builder.slot_kenpom_probs("Gamma", ODDS), ODDS["Gamma"])

    def test_first_four_slot_missing_one_team_is_left_blank(self):
        # Half a slot's odds would look like a real number; blank is caught by the dashboard.
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(builder.slot_kenpom_probs("Alpha/Delta", ODDS))


class RegionOrder(unittest.TestCase):
    def test_teams_csv_lists_regions_in_the_bracket_files_order(self):
        bracket = {
            "W1": {"seed": 1, "region": "West"}, "W2": {"seed": 2, "region": "West"},
            "E2": {"seed": 2, "region": "East"}, "E1": {"seed": 1, "region": "East"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "teams.csv"
            with contextlib.redirect_stdout(io.StringIO()):
                builder.build_csv(bracket, {}, {}, {}, {}, {}, str(out))
            with open(out, newline="") as fh:
                rows = [(r["region"], r["seed"]) for r in csv.DictReader(fh)]
        self.assertEqual(rows, [("West", "1"), ("West", "2"), ("East", "1"), ("East", "2")])


if __name__ == "__main__":
    unittest.main()
