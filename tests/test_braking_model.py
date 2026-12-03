"""Automated tests for braking_model.py  (run: python -m unittest discover tests)

These tests are part of the teaching material, not decoration. Each one is a
claim the model makes, written as a thing a machine can check. Learners read
them to see what "the model is correct" actually means, and they extend the
suite when they add a feature.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import braking_model as bm


class TestUnits(unittest.TestCase):
    def test_kph_to_ms_uses_3_point_6(self):
        self.assertAlmostEqual(bm.kph_to_ms(36.0), 10.0, places=6)

    def test_mph_to_ms(self):
        self.assertAlmostEqual(bm.mph_to_ms(70.0), 31.2928, places=3)

    def test_round_trip(self):
        self.assertAlmostEqual(bm.ms_to_kph(bm.kph_to_ms(87.5)), 87.5, places=9)


class TestReactionPhase(unittest.TestCase):
    def test_thirty_mph_thinking_distance_is_nine_metres(self):
        # Highway Code: 30 mph -> 9 m thinking distance at 0.67 s.
        speed = bm.mph_to_ms(30)
        self.assertAlmostEqual(bm.reaction_distance(speed), 8.97, places=1)

    def test_reaction_distance_is_linear_in_speed(self):
        a = bm.reaction_distance(10.0)
        b = bm.reaction_distance(20.0)
        self.assertAlmostEqual(b, 2 * a, places=9)

    def test_zero_speed_is_allowed(self):
        self.assertEqual(bm.reaction_distance(0.0), 0.0)

    def test_negative_speed_rejected(self):
        with self.assertRaises(ValueError):
            bm.reaction_distance(-1.0)


class TestBrakingPhase(unittest.TestCase):
    def test_doubling_speed_quadruples_braking_distance(self):
        # The core pattern-recognition claim of the whole lesson.
        near = bm.braking_distance(10.0, 0.8)
        far = bm.braking_distance(20.0, 0.8)
        self.assertAlmostEqual(far, 4 * near, places=9)

    def test_halving_friction_doubles_distance(self):
        grippy = bm.braking_distance(15.0, 0.8)
        slippery = bm.braking_distance(15.0, 0.4)
        self.assertAlmostEqual(slippery, 2 * grippy, places=9)

    def test_known_value_dry_road_fifty_kph(self):
        # v = 13.889 m/s, mu = 0.8 -> 13.889^2 / (2 * 9.81 * 0.8) = 12.29 m
        self.assertAlmostEqual(bm.braking_distance(bm.kph_to_ms(50), 0.8), 12.29, places=2)

    def test_zero_friction_rejected(self):
        with self.assertRaises(ValueError):
            bm.braking_distance(15.0, 0.0)


class TestComposition(unittest.TestCase):
    def test_total_is_sum_of_phases(self):
        result = bm.stopping_distance(60, "wet_asphalt")
        self.assertAlmostEqual(
            result.total_m, result.reaction_m + result.braking_m, places=9
        )

    def test_reaction_share_falls_as_speed_rises(self):
        slow = bm.stopping_distance(20)
        fast = bm.stopping_distance(120)
        self.assertGreater(slow.reaction_share, fast.reaction_share)

    def test_unknown_condition_message_lists_options(self):
        with self.assertRaises(ValueError) as ctx:
            bm.stopping_distance(50, "gravel")
        self.assertIn("dry_asphalt", str(ctx.exception))


class TestSafeSpeed(unittest.TestCase):
    def test_safe_speed_actually_fits(self):
        for sight in (20, 40, 80, 150):
            for key in bm.ROAD_CONDITIONS:
                speed = bm.safe_speed_kph(sight, key)
                if speed > 0:
                    self.assertLessEqual(
                        bm.stopping_distance(speed, key).total_m, sight + 1e-6
                    )

    def test_analytic_matches_bisection(self):
        # Two independent implementations agreeing is stronger evidence than
        # either one alone.
        for sight in (25, 60, 110):
            for key in bm.ROAD_CONDITIONS:
                self.assertAlmostEqual(
                    bm.safe_speed_kph(sight, key),
                    bm.safe_speed_kph_by_search(sight, key),
                    delta=0.5,
                )

    def test_ice_returns_very_low_speed(self):
        # 20 m of visibility on ice: the model allows roughly 24 km/h, i.e.
        # walking pace is the only truly safe option. The assertion is
        # deliberately generous so the test survives a tweak to mu.
        self.assertLess(bm.safe_speed_kph(20, "ice"), 30.0)


class TestValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parent.parent / "data" / "highway_code_uk.csv"
        cls.rows = bm.load_reference(path)

    def test_reference_file_has_six_rows(self):
        self.assertEqual(len(self.rows), 6)

    def test_model_tracks_published_table(self):
        comparison = bm.compare_with_reference(self.rows)
        mean_abs_error = sum(abs(r["error_pct"]) for r in comparison) / len(comparison)
        # Deliberately loose: the published table is rounded to whole metres.
        self.assertLess(mean_abs_error, 15.0)

    def test_implied_friction_is_consistent_across_speeds(self):
        mu_values = [
            bm.implied_mu(bm.mph_to_ms(r["speed_mph"]), r["braking_m"])
            for r in self.rows
        ]
        spread = max(mu_values) - min(mu_values)
        self.assertLess(spread, 0.10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
