import json
import math
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import step3_r05_r06_suite as m


class RepairRegressions(unittest.TestCase):
    def test_t21_exact_tie(self):
        cost = lambda x: (6 + x) * (Fraction(1, 2) + Fraction(1, x))
        self.assertEqual(cost(3), Fraction(15, 2))
        self.assertEqual(cost(4), cost(3))
        self.assertTrue(all(cost(i) > cost(3) for i in [1, 2, 5, 6, 7, 8]))
        for grid in [(1, 2, 3, 4, 5, 6), (4, 3)]:
            row = m.sweep_control_repeats_r06(grid)
            self.assertEqual(row["recommended_integer_m_c"], 3)
            self.assertEqual(row["tied_integer_m_c"], [3, 4])

    def test_real_contrast_width_rules_out_false_safe(self):
        row = m.scan_safe_zone_r05([.5], [4])[0]
        self.assertAlmostEqual(row["max_halfwidth"], .15692)
        self.assertAlmostEqual(row["b_T_halfwidth"], .25700)
        self.assertFalse(row["safe"])
        self.assertTrue(m.scan_safe_zone_r05([.5], [2])[0]["safe"])

    def test_control_boundary_is_not_a_passing_band(self):
        row = m.evaluate_block_r05(.6, {"T+":.9, "T-":.3}, [.95, .95, 1])
        self.assertEqual(row["contrasts"]["b_T"]["reason"], "boundary")
        self.assertIsNone(row["contrasts"]["b_T"]["within_rounding_band"])
        self.assertEqual(row["residuals_C"]["T+"]["reason"], "boundary")
        self.assertIsNotNone(row["contrasts"]["g_T"]["point"])
        self.assertEqual(row["prob_scale_uncensored"]["n_controls_boundary"], 1)
        self.assertAlmostEqual(row["prob_scale_uncensored"]["control_mean_signed_error"], 11/30)
        row = m.evaluate_block_r05(.6, {"T+":1, "T-":.3}, [.6])
        self.assertIsNone(row["contrasts"]["b_T"]["within_rounding_band"])
        self.assertAlmostEqual(row["prob_scale_uncensored"]["signed_errors"]["T+"], 1/7)

    def test_missing_control_is_distinct_from_boundary(self):
        row = m.evaluate_block_r05(.6, {"T+":.9, "T-":.3}, [.6, None, .6])
        self.assertEqual(row["contrasts"]["b_T"]["reason"], "ok")
        self.assertEqual(row["prob_scale_uncensored"]["n_controls_missing"], 1)
        self.assertEqual(row["prob_scale_uncensored"]["n_controls_boundary"], 0)

    def test_invalid_predictions_and_lr_do_not_fall_through(self):
        for v in [-.1, 1.1, float("nan"), float("inf")]:
            with self.subTest(v=v):
                with self.assertRaises(ValueError):
                    m.evaluate_block_r05(.6, {"T+":v}, [.6])
                with self.assertRaises(ValueError):
                    m.evaluate_block_r05(.6, {"T+":.6}, [v])
        for lr in [0,-1,float("nan"),float("inf")]:
            with self.assertRaises(ValueError):
                m.evaluate_block_r05(.6, {"T+":.6}, [.6], {"T+":lr})
        with self.assertRaises(ValueError):
            m.evaluate_block_r05(.6, {"U+":.6,"W+":.7}, [.6])

    def test_bayes_identity_and_extremes(self):
        for q in [Fraction(1, 100),Fraction(1, 2),Fraction(99, 100)]:
            for lr in [Fraction(1, 100),Fraction(1, 2),Fraction(1),Fraction(2),Fraction(100)]:
                ref = q * lr / (1 - q + q * lr)
                self.assertAlmostEqual(m.bayes_posterior(float(q),float(lr)),float(ref),places=14)
        self.assertEqual(m.bayes_posterior(0, 1), 0)
        self.assertEqual(m.bayes_posterior(1, 1), 1)
        self.assertEqual(m.bayes_posterior(.6, 0), 0)
        self.assertTrue(math.isfinite(m.logit(5e-324)))
        with self.assertRaises(ValueError):
            m.bayes_posterior(1, 0)

    def test_zero_weight_does_not_invalidate_contrast(self):
        result = m.contrast_rounding_band({"T+":.6, "C":1}, {"T+":1,"C":0})
        self.assertEqual(result["reason"],"ok")
        self.assertAlmostEqual(result["point"],m.logit(.6))

    def test_cli_and_deterministic_strict_json(self):
        mod = str(Path(m.__file__).resolve())
        def reject_non_json(token):
            raise ValueError(token)
        with tempfile.TemporaryDirectory() as d:
            paths = [Path(d)/x for x in ["a.json","b.json"]]
            for f in paths:
                subprocess.run([sys.executable, "-I", "-B", mod, "--json", str(f), "--trials", "100", "--seed", "42"], check=True, stdout=subprocess.DEVNULL)
            self.assertEqual(paths[0].read_bytes(),paths[1].read_bytes())
            saved = json.loads(paths[0].read_text(encoding="utf-8"),parse_constant=reject_non_json)
            self.assertEqual(len(saved["self_tests"]),7)
            self.assertEqual(saved["schema"], "step3_r05_r06_v3_6_repaired")
            bad = subprocess.run([sys.executable,"-I","-B",mod,"--trials","0"],capture_output=True,text=True,encoding="utf-8")
            self.assertEqual(bad.returncode,2)
            self.assertIn("must be >= 1",bad.stderr)


if __name__ == "__main__":
    unittest.main()
