from fractions import Fraction as F
import unittest

from pilot_preflight import freeze_plan, final_scoring, strict_r13_decisions
from r13_exact_reference import cp_accepts
from test_a_pilot_reference import fixture


class TestPilotPreflight(unittest.TestCase):
    def test_interim_data_cannot_invoke_gate(self):
        plan, verdicts = fixture(46)
        frozen = freeze_plan(plan, n_families=46)
        self.assertEqual(final_scoring(frozen, plan, verdicts[:29*4], finalized=True),
                         {"decision": "incomplete"})
        self.assertEqual(final_scoring(frozen, plan, verdicts, finalized=False),
                         {"decision": "incomplete"})
        self.assertEqual(final_scoring(frozen, plan, verdicts, finalized=True)["decision"],
                         "synthetic_criteria_met")

    def test_manifest_invariance_and_tampering(self):
        plan, verdicts = fixture(2)
        frozen = freeze_plan(plan, n_families=2)
        self.assertEqual(frozen, freeze_plan(reversed(plan), n_families=2))
        self.assertEqual(final_scoring(frozen, plan, verdicts, finalized=True),
                         final_scoring(frozen, reversed(plan), reversed(verdicts), finalized=True))
        altered = [("new", *plan[0][1:]), *plan[1:]]
        for other in (altered, [*plan, plan[0]], plan[:-4]):
            with self.assertRaises(ValueError):
                final_scoring(frozen, other, verdicts, finalized=True)

    def test_unknown_stays_in_fixed_denominator(self):
        plan, verdicts = fixture(30)
        frozen = freeze_plan(plan, n_families=30)
        for label, expected in (("unknown", "unresolved"), ("refusal", "robust_pass")):
            result = final_scoring(frozen, plan, [(verdicts[0][0], label), *verdicts[1:]],
                                   finalized=True)
            self.assertEqual(result["support"]["A00"], 30)
            self.assertEqual(result["fpr_sensitivity"], expected)

    def test_archive_boundary_is_fail_closed(self):
        neg = [0]*285 + ["early"]*15
        hold = ["early"]*30
        self.assertEqual(strict_r13_decisions(neg, 286, hold),
                         {"status": "blocked", "alarms": None})
        self.assertEqual(strict_r13_decisions([0]*286+["early"]*14, 286, [0, "early", 1]),
                         {"status": "evaluated", "alarms": (False, True, True)})
        for bad in (0, -1, True):
            with self.assertRaises(ValueError):
                strict_r13_decisions([0, 1, 2], bad, [0])
        with self.assertRaises(ValueError):
            strict_r13_decisions([0], 1, [float("nan")])

    def test_exact_peeking_inflation(self):
        q, p = F(9,10), F(1,10)
        self.assertTrue(cp_accepts(29, 0, p, bound="upper"))
        self.assertFalse(cp_accepts(29, 1, p, bound="upper"))
        self.assertTrue(cp_accepts(46, 1, p, bound="upper"))
        self.assertFalse(cp_accepts(46, 2, p, bound="upper"))
        fixed = q**46 + 46*p*q**45
        two_looks = q**29 + 29*p*q**45
        self.assertLess(fixed, F(1,20))
        self.assertGreater(two_looks, F(7,100))

    def test_cluster_replication_cannot_supply_independent_families(self):
        plan, _ = fixture(30)
        duplicates = [(f"{case}/{i}", family, truth) for case, family, truth in plan for i in range(10)]
        with self.assertRaises(ValueError):
            freeze_plan(duplicates, n_families=300)
        with self.assertRaises(ValueError):
            freeze_plan(duplicates, n_families=30)


if __name__ == "__main__":
    unittest.main()
