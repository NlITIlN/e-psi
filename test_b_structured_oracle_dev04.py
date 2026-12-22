import unittest
from b_structured_oracle_dev04 import *
class StructuredOracle(unittest.TestCase):
    def test_latent_mixture(self):
        r=candidate_latent()
        self.assertEqual((r["T+"]["likelihood_false"],r["T+"]["lr"],r["T+"]["exact"],r["T+"]["grid"]),("1/6","21/5","21/26","4/5"))
        self.assertEqual((r["T-"]["lr"],r["T-"]["exact"],r["T-"]["grid"]),("9/25","9/34","1/4"))
    def test_dependent_union(self):
        r=candidate_union()
        self.assertEqual((r["T+"]["likelihood_true"],r["T+"]["likelihood_false"],r["T+"]["lr"],r["T+"]["exact"]),("4/5","2/5","2","2/5"))
        self.assertEqual((r["T-"]["lr"],r["T-"]["exact"]),("1/3","1/10"))
        # notH joint .10 differs from independence product .06.
        self.assertNotEqual(F(1,10),F(1,5)*F(3,10))
    def test_invalid_frechet_bounds(self):
        for a,b,j in (("1/5","3/10","2/5"),("4/5","4/5","1/10"),("1/3","1/3","-1/10")):
            with self.assertRaises(ValueError):union_outcomes(a,b,j)
    def test_alternative_boundary_lr(self):
        p={"H":"1/2","N":"1/2"}
        d={"H":{"+":1,"-":0},"N":{"+":0,"-":1}}
        r=structured(p,d,"H",{"+"});self.assertEqual(r["exact"],"1");self.assertIsNone(r["lr"]);self.assertEqual(r["logit_lr_reason"],"infinite_lr")
        r=structured(p,d,"H",{"-"});self.assertEqual(r["exact"],"0");self.assertEqual(r["lr"],"0");self.assertEqual(r["logit_lr_reason"],"zero_lr")
    def test_false_distribution_and_impossible_event(self):
        p={"H":"1/2","N":"1/2"}
        with self.assertRaises(ValueError):structured(p,{"H":{"+":1,"-":0},"N":{"+":1,"-":1}},"H",{"+"})
        d={"H":{"+":1,"-":0},"N":{"+":1,"-":0}}
        with self.assertRaises(ValueError):structured(p,d,"H",{"-"})
    def test_shared_symbol_cancellation(self):
        r=image_shared_variables({"x":F(3,20)},[("x",F(1,2)),("x",-F(1,2))])
        self.assertTrue(r["exact_contains_target"]);self.assertTrue(r["lower_attained"]);self.assertEqual(r["exp_scaled_lower"],r["exp_scaled_upper"])
    def test_distinct_equal_values_not_same_variable(self):
        r=image_shared_variables({"x":F(3,20),"y":F(3,20)},[("x",1),("y",-1)])
        self.assertNotEqual(r["exp_scaled_lower"],r["exp_scaled_upper"]);self.assertFalse(r["lower_attained"]);self.assertTrue(r["exact_contains_target"])
    def test_combining_nonzero_mixed_sign(self):
        r=image_shared_variables({"x":F(1,10)},[("x",F(2,3)),("x",-F(1,6))])
        self.assertEqual(r,image({"x":F(1,10)},{"x":F(1,2)}))
    def test_multinomial_signal_midpoint(self):
        d={"H":{"red":"1/2","blue":"3/10","green":"1/5"},"N":{"red":"1/5","blue":"1/2","green":"3/10"}}
        r=structured({"H":"2/5","N":"3/5"},d,"H",{"red"})
        self.assertEqual((r["exact"],r["grid"]),("5/8","3/5"))
