"""End-to-end synthetic plan-to-report tests for v3.6-P0.1."""
from fractions import Fraction as F
import unittest

from a_pilot_reference import CLASSES, audit, conservative_lower
from r13_exact_reference import cp_accepts


def fixture(n):
    plan = [(f"{i}/{label}", str(i), label) for i in range(n) for label in CLASSES]
    return plan, [(case, truth) for case, _, truth in plan]


class TaskAPilot(unittest.TestCase):
    def test_exact_grid_bounds_are_conservative_and_maximal(self):
        for n in (1, 8, 29):
            for x in range(n+1):
                lower = conservative_lower(n, x)
                self.assertTrue(cp_accepts(n, x, lower, bound="lower", tail=F(1, 80)))
                self.assertFalse(cp_accepts(n, x, lower + F(1, 10**6),
                                            bound="lower", tail=F(1, 80)))

    def test_perfect_pilot_uses_fixed_fpr_floor(self):
        short = audit(*fixture(28))
        enough = audit(*fixture(29))
        self.assertEqual(short["decision"], "synthetic_criteria_not_met")
        self.assertEqual(short["fpr_sensitivity"], "criterion_not_met")
        self.assertGreaterEqual(enough["ba4_lower"], F(4,5))
        self.assertEqual(enough["decision"], "synthetic_criteria_met")
        self.assertEqual(enough["coverage"], 1)

    def test_missing_negative_is_not_a_known_refusal(self):
        plan, pred = fixture(29)
        missing = audit(plan, pred[1:])
        refusal = audit(plan, [(pred[0][0], "refusal"), *pred[1:]])
        self.assertEqual(missing["support"]["A00"], 29)
        self.assertEqual(missing["coverage"], F(115,116))
        self.assertEqual(refusal["coverage"], missing["coverage"])
        self.assertEqual(missing["fpr_possible_counts"], (0,1))
        self.assertEqual(refusal["fpr_possible_counts"], (0,0))
        self.assertEqual(missing["fpr_sensitivity"], "unresolved")
        self.assertEqual(refusal["fpr_sensitivity"], "robust_pass")
        self.assertEqual(missing["matrix"]["A00"]["unknown"], 1)
        self.assertEqual(refusal["matrix"]["A00"]["refusal"], 1)

    def test_binary_perfect_can_fail_diagnosis_gate(self):
        plan, pred = fixture(29)
        triage_only = [(case, label if label == "A00" else "A10") for case, label in pred]
        r = audit(plan, triage_only)
        self.assertEqual(r["fpr_sensitivity"], "robust_pass")
        self.assertEqual(r["ba4_point_conservative"], F(1,2))
        self.assertEqual(r["decision"], "synthetic_criteria_not_met")

    def test_unknown_truth_blocks_and_bad_plan_or_outcomes_fail(self):
        plan, pred = fixture(2)
        case, family, _ = plan[0]
        self.assertEqual(audit([(case, family, None), *plan[1:]], pred)["decision"],
                         "insufficient_design_or_truth")
        self.assertEqual(audit([], [])["decision"], "insufficient_design_or_truth")
        for p, r in [(plan[1:], pred[1:]), (plan + [plan[0]], pred), (plan, pred + [pred[0]]),
                     (plan, pred + [("unplanned", "A00")]), (plan, [(case, "bad")])]:
            with self.assertRaises(ValueError):
                audit(p, r)
