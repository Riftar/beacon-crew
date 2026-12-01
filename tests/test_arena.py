from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from arena import BEACONS, MAX_ENERGY, PADS, WALKABLE, paths, run


ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = json.loads((ROOT / "fixtures/scenarios.json").read_text())


class ArenaTests(unittest.TestCase):
    def test_path_search_avoids_walls_and_occupied_tiles(self):
        reach = paths((2, 1), {(3, 1)})
        self.assertNotIn((3, 1), reach)
        self.assertNotIn((4, 1), reach)
        self.assertEqual(reach[(2, 0)], (1, (2, 0)))
        self.assertGreater(reach[(5, 1)][0], 3)

    def test_match_positions_energy_and_scoring(self):
        result = run(**SCENARIOS[0])
        self.assertEqual(result, run(**SCENARIOS[0]))
        accumulated = Counter()
        for prior, frame in zip(result["frames"], result["frames"][1:]):
            seen = set()
            for old, bot in zip(prior["bots"], frame["bots"]):
                point = (bot["x"], bot["y"])
                self.assertIn(point, WALKABLE)
                self.assertNotIn(point, seen)
                seen.add(point)
                self.assertLessEqual(abs(old["x"] - bot["x"]) + abs(old["y"] - bot["y"]), 1)
                self.assertTrue(0 <= bot["energy"] <= MAX_ENERGY)
                if point in PADS[bot["team"]]:
                    self.assertGreaterEqual(bot["energy"], min(MAX_ENERGY, old["energy"] + 3))
                if point in BEACONS:
                    accumulated[bot["team"]] += 1
            for team, score in frame["score"].items():
                self.assertEqual(score, accumulated[team])
        self.assertGreater(sum(accumulated.values()), 0)
        self.assertNotEqual(result["frames"], run(**SCENARIOS[1])["frames"])

    def test_decisions_are_the_highest_scored_available_option(self):
        actions = set()
        for frame in run(**SCENARIOS[0])["frames"][1:]:
            for bot in frame["bots"]:
                decision = bot["decision"]
                self.assertEqual(decision["choice"], decision["options"][0])
                scores = [option["score"] for option in decision["options"]]
                self.assertEqual(scores, sorted(scores, reverse=True))
                self.assertTrue(decision["choice"]["reason"])
                actions.add(decision["choice"]["action"])
        self.assertTrue({"Claim beacon", "Hold beacon", "Recharge", "Support"} <= actions)

    def test_opening_turn_is_a_tie_with_no_beacon_claims(self):
        result = run(**SCENARIOS[2])
        self.assertEqual(result["frames"][-1]["score"], {"amber": 0, "blue": 0})
        self.assertIsNone(result["winner"])

    def test_cli_exports_replay_and_checks_turn_limit(self):
        with TemporaryDirectory() as temp:
            output = Path(temp) / "arena.html"
            command = [sys.executable, "beacon_crew.py"]
            subprocess.run(command + ["--turns", "4", "--html", str(output)],
                           cwd=ROOT, check=True, capture_output=True)
            document = output.read_text()
            self.assertIn('"turns":4', document)
            self.assertNotIn("__RUN_DATA__", document)
            result = subprocess.run(command + ["--turns", "241"], cwd=ROOT,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("turns", result.stderr)
