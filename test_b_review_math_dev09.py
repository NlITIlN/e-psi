from fractions import Fraction as F
from math import log
import unittest
from b_review_math_dev09 import scale_bounds,symbolic_inverse,midpoint,probability_descriptive
from b_control_gate_dev02 import assess

class ReviewMathTests(unittest.TestCase):
    def test_studio_pair_robust_not_just_point(self):
        r=scale_bounds([F(19,20),F(1,5)],F(3,5))
        self.assertEqual((r["mean_lower"],r["mean_upper"],r["endpoints_attained"]),("11/20","3/5",False))
        self.assertEqual((r["odds_product_lower"],r["odds_product_target"]),("259/99","9/4"))
        self.assertEqual((r["mean_probability_sign_all"],r["mean_logit_sign_all"]),(-1,1))
    def test_fixed_three_and_mirror(self):
        r=scale_bounds([F(3,10),F(9,20),F(19,20)],F(3,5))
        self.assertEqual((r["mean_upper"],r["odds_product_lower"],r["odds_product_target"]),("71/120","6919/2001","27/8"))
        self.assertEqual((r["mean_probability_sign_all"],r["mean_logit_sign_all"]),(-1,1))
        z=scale_bounds([F(7,10),F(11,20),F(1,20)],F(2,5))
        self.assertEqual((z["mean_probability_sign_all"],z["mean_logit_sign_all"]),(1,-1))
    def test_gate_off_center_prior_not_symmetric_halfwidth(self):
        p=F(5,8);q=F(3,5);a,b=F(23,40),F(5,8)
        f=lambda x:log(float(x/(1-x)))
        self.assertTrue(assess(p,dict.fromkeys(("C1","C2","C3"),q))["control_logit_gate_pass"])
        self.assertGreater(abs(f(q)-f(p)),(f(b)-f(a))/2)
    def test_symbolic_exact(self):
        self.assertEqual(symbolic_inverse(),["0"]*6)
    def test_realizable_binary_double_midpoint(self):
        r=midpoint()
        self.assertEqual((r["likelihood_H"],r["likelihood_not_H"]),("121/160","77/480"))
        self.assertEqual(r["exact"],["33/40","9/40"])
        self.assertEqual(r["rounded"],["4/5","1/5"])
        self.assertTrue(r["pair"]["pair_exact_joint"])
        self.assertTrue(r["odd_pair"]["pair_closure_joint"])
        self.assertFalse(r["odd_pair"]["pair_exact_joint"])
        self.assertTrue(r["full_controls"]["joint_control_relative"])
    def test_probability_scale_keeps_off_grid_descriptive(self):
        rows=probability_descriptive()
        self.assertEqual(sum(r["numeric_errors_observed"] for r in rows),36)
        bad=[r for b in rows for r in b["rows"] if not r["contract_grid_valid"]]
        self.assertEqual(len(bad),2)
        self.assertEqual({(r["value"],r["absolute_error"],r["reason"]) for r in bad},
            {("21/50","3/25","off_grid"),("11/25","1/25","off_grid")})
    def test_boundary_and_float_not_silently_adjusted(self):
        for v in (0,1,F(21,50),0.5):
            with self.assertRaises((ValueError,TypeError)):
                scale_bounds([v],F(3,5))
    def test_receipt_rebuild_pinned(self):
        from b_review_math_dev09 import build
        from b_runner_dev01 import BASE,sha,strict_json
        raw=(BASE/"evidence/v36_b_review_math_dev09_2026-12-23.json").read_bytes()
        self.assertEqual(sha(raw),"e203258753a5766b624d169a228fdd58d0171585963f1d1cd252f6e460097927")
        self.assertEqual(build(),strict_json(raw))
if __name__=="__main__":unittest.main()