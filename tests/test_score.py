#!/usr/bin/env python3
"""Unit tests for scripts/score.py (stdlib only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import score  # noqa: E402


def base_input(**overrides):
    data = {
        "problem": 4,
        "demand": 4,
        "access": 4,
        "validation_speed": 4,
        "revenue_margin": 4,
        "differentiation": 4,
        "durability": 4,
        "founder_skills": 1,
        "founder_customer_access": 1,
        "founder_time": 1,
        "founder_capital": 1,
        "founder_risk_tolerance": 1,
        "confidence": "Medium",
        "blocker": False,
        "web_access": True,
    }
    data.update(overrides)
    return data


class ScoreScriptTests(unittest.TestCase):
    def test_weights_total_100(self):
        self.assertEqual(sum(score.COMMERCIAL_WEIGHTS.values()), 100)

    def test_minimum_and_maximum_scores(self):
        low = score.evaluate(
            base_input(
                problem=1,
                demand=1,
                access=1,
                validation_speed=1,
                revenue_margin=1,
                differentiation=1,
                durability=1,
            )
        )
        self.assertEqual(low["score"], 0.0)
        self.assertEqual(low["score_upper"], 0.0)

        high = score.evaluate(
            base_input(
                problem=5,
                demand=5,
                access=5,
                validation_speed=5,
                revenue_margin=5,
                differentiation=5,
                durability=5,
            )
        )
        self.assertEqual(high["score"], 100.0)
        self.assertEqual(high["score_upper"], 100.0)

    def test_prompt_example_exact_output(self):
        example = {
            "problem": 4,
            "demand": 3,
            "access": 3,
            "validation_speed": 4,
            "revenue_margin": 3,
            "differentiation": 2,
            "durability": 4,
            "founder_skills": 2,
            "founder_customer_access": 1,
            "founder_time": 2,
            "founder_capital": None,
            "founder_risk_tolerance": 1,
            "confidence": "Medium",
            "blocker": False,
            "web_access": True,
        }
        expected = {
            "score": 58.75,
            "score_upper": 58.75,
            "unknowns": ["founder_capital"],
            "founder_fit": "Medium",
            "founder_fit_incomplete": True,
            "confidence": "Medium",
            "verdict": "Pivot",
        }
        self.assertEqual(score.evaluate(example), expected)

    def test_invalid_ratings_and_booleans_rejected(self):
        bad_cases = [
            base_input(problem=0),
            base_input(problem=6),
            base_input(problem=True),
            base_input(demand=False),
            base_input(problem=3.5),
            base_input(founder_skills=-1),
            base_input(founder_skills=3),
            base_input(founder_capital=True),
            base_input(confidence="Very High"),
            base_input(blocker="false"),
            base_input(web_access=1),
        ]
        for case in bad_cases:
            with self.assertRaises(ValueError):
                score.evaluate(case)

    def test_missing_and_extra_keys_exit_nonzero(self):
        missing = base_input()
        del missing["problem"]
        extra = base_input(unexpected=1)

        script_path = SCRIPTS_DIR / "score.py"
        for payload in (missing, extra):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
                json.dump(payload, tf)
                tmp_path = Path(tf.name)
            try:
                proc = subprocess.run(
                    [sys.executable, str(script_path), str(tmp_path)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertTrue(proc.stderr.strip())
            finally:
                tmp_path.unlink(missing_ok=True)

    def test_verdict_table(self):
        # Score 38.75 -> Stop (20*0.5 + 20*0.25 + 15*0.25 + 15*0.5 + 10*0.5 + 10*0.5 + 10*0.25 = 38.75)
        r = score.evaluate(
            base_input(
                problem=3, demand=2, access=2, validation_speed=3,
                revenue_margin=3, differentiation=3, durability=2,
            )
        )
        self.assertEqual(r["score"], 38.75)
        self.assertEqual(r["verdict"], "Stop")

        # Score 40 -> Investigate
        r = score.evaluate(
            base_input(
                problem=3, demand=3, access=3, validation_speed=3,
                revenue_margin=1, differentiation=1, durability=3,
            )
        )
        self.assertEqual(r["score"], 40.0)
        self.assertEqual(r["verdict"], "Investigate")

        # Score 68.75, demand 3 -> Investigate
        # problem=4 (15), demand=3 (10), access=4 (11.25), validation_speed=4 (11.25),
        # revenue_margin=4 (7.5), differentiation=4 (7.5), durability=3.5? No, use:
        # problem=4(15)+demand=3(10)+access=5(15)+validation_speed=4(11.25)+revenue_margin=4(7.5)+diff=3(5)+dur=3(5)=68.75
        r = score.evaluate(
            base_input(
                problem=4, demand=3, access=5, validation_speed=4,
                revenue_margin=4, differentiation=3, durability=3,
            )
        )
        self.assertEqual(r["score"], 68.75)
        self.assertEqual(r["verdict"], "Investigate")

        # Score 70, demand 3 -> Go to paid test
        r = score.evaluate(
            base_input(
                problem=4, demand=3, access=4, validation_speed=4,
                revenue_margin=4, differentiation=4, durability=4,
            )
        )
        self.assertEqual(r["score"], 70.0)
        self.assertEqual(r["verdict"], "Go to paid test")

        # Score 75 (max reachable with demand=2, problem=3), demand 2, problem 3 -> Investigate
        r = score.evaluate(
            base_input(
                problem=3, demand=2, access=5, validation_speed=5,
                revenue_margin=5, differentiation=5, durability=5,
            )
        )
        self.assertEqual(r["score"], 75.0)
        self.assertEqual(r["verdict"], "Investigate")

        # Score 80, demand 2, problem 4 -> Pivot
        r = score.evaluate(
            base_input(
                problem=4, demand=2, access=5, validation_speed=5,
                revenue_margin=5, differentiation=5, durability=5,
            )
        )
        self.assertEqual(r["score"], 80.0)
        self.assertEqual(r["verdict"], "Pivot")

        # Strong score, Low confidence -> Investigate
        r = score.evaluate(base_input(confidence="Low"))
        self.assertEqual(r["verdict"], "Investigate")

        # Strong score, Low founder fit -> Investigate
        r = score.evaluate(
            base_input(
                founder_skills=1, founder_customer_access=1, founder_time=1,
                founder_capital=1, founder_risk_tolerance=0,
            )
        )
        self.assertEqual(r["founder_fit"], "Low")
        self.assertEqual(r["verdict"], "Investigate")

        # Confirmed blocker, Low confidence -> Stop
        r = score.evaluate(base_input(blocker=True, confidence="Low"))
        self.assertEqual(r["verdict"], "Stop")

        # Otherwise Go, no web access -> Investigate
        r = score.evaluate(base_input(web_access=False))
        self.assertEqual(r["verdict"], "Investigate")

        # Below 40 only because of unknowns -> Investigate
        r = score.evaluate(
            base_input(
                problem=None, demand=None, access=None, validation_speed=None,
                revenue_margin=1, differentiation=1, durability=1,
            )
        )
        self.assertLess(r["score"], 40.0)
        self.assertGreaterEqual(r["score_upper"], 40.0)
        self.assertEqual(r["verdict"], "Investigate")

        # Problem 5, demand unknown -> Investigate (not Pivot, since demand is unknown)
        r = score.evaluate(
            base_input(
                problem=5, demand=None, access=4, validation_speed=4,
                revenue_margin=4, differentiation=4, durability=4,
            )
        )
        self.assertEqual(r["verdict"], "Investigate")
        self.assertIn("demand", r["unknowns"])


if __name__ == "__main__":
    unittest.main()
