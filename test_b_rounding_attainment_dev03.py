import unittest,json
from fractions import Fraction as F
from b_rounding_attainment_dev03 import *
from bc_candidate_reference import rounded
class AttainmentTests(unittest.TestCase):
    def test_cells_and_ties(self):
        for k in range(1,20):
            p=F(k,20);lo,hi,closed=cell(p)
            self.assertEqual(rounded(lo,STEP)==p,closed)
            self.assertEqual(rounded(hi,STEP)==p,closed)
        self.assertEqual(rounded(F(1,40),STEP),0)
        self.assertEqual(rounded(F(39,40),STEP),1)
        self.assertEqual(rounded(F(1,8),STEP),F(1,10))
    def test_mixed_sign_open_infimum(self):
        # x rounds to .15, y rounds to .10. Their cells touch at .125.
        # x>.125>=y, so logit(x)-logit(y)>0, but infimum is zero.
        v=image({"x":F(3,20),"y":F(1,10)},{"x":1,"y":-1})
        self.assertTrue(v["closure_contains_target"]);self.assertFalse(v["exact_contains_target"])
        self.assertFalse(v["lower_attained"]);self.assertEqual(F(v["exp_scaled_lower"]),1)
    def test_closed_mixed_sign_endpoint(self):
        v=image({"x":F(1,10),"y":F(1,10)},{"x":1,"y":-1},[(odds(F(3,40))/odds(F(1,8)),1)])
        self.assertTrue(v["lower_attained"]);self.assertTrue(v["upper_attained"])
        self.assertEqual(v["exp_scaled_lower"],v["exp_scaled_target"])
        self.assertTrue(v["exact_contains_target"])
    def test_fractional_weights(self):
        d=image({"a":F(1,10),"b":F(3,20)},{"a":F(1,2),"b":-F(1,3)},[(F(2),F(1,5))])
        self.assertEqual(d["scale"],30)
        self.assertEqual(F(d["exp_scaled_lower"]),odds(F(3,40))**15*odds(F(7,40))**-10)
    def test_boundary_and_off_grid(self):
        for p in (0,1,F(1,100)):
            with self.assertRaises(ValueError):image({"x":p},{"x":1})
        with self.assertRaises(TypeError):image({"x":F(1,10)},{"x":0.5})
    def test_zero_coefficients(self):
        d=image({},{"unused":0});self.assertTrue(d["exact_contains_target"])
        self.assertEqual(d["exp_scaled_lower"],"1")
    def test_replay_and_original_hull(self):
        d=replay()
        self.assertEqual(d,json.loads((BASE/"evidence/v36_b_exact_attainment_dev03_2026-12-23.json").read_bytes()))
        self.assertEqual(d["counts"],{"calculable":268,"closure_contains":62,"exact_contains":55,"closure_only":7,"floating_closure_mismatch":3})
        self.assertEqual(sum(r["contrasts"].get("g:T",{}).get("exact_contains_target",False) for r in d["blocks"]),2)
        for block in d["blocks"]:
            for v in block["contrasts"].values():
                self.assertFalse(v["exact_contains_target"] and not v["closure_contains_target"])
                if v["legacy_float_differs_from_exact_closure"]:
                    self.assertTrue(v["closure_only"]);self.assertFalse(v["legacy_float_hull_contains_target"])
    def test_boundary_arm_blocks_only_dependent_contrast(self):
        # direct synthetic row vector, valid control .60; T+ boundary.
        from runner_dev02_supplement import block_metrics
        rows={k:{"value":"3/5","valid":True} for k in B_ARMS}
        rows["T+"]["value"]="1"
        r=block_metrics("disk_base",rows)
        self.assertTrue(r["control"]["control_logit_gate_pass"])
        self.assertIsNone(r["pairs"]["T"]["g_residual"])
        self.assertNotIn("T+",r["r0"]);self.assertNotIn("T+",r["rC"])
        self.assertIsNotNone(r["pairs"]["F"]["g_residual"])
