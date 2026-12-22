import unittest
from fractions import Fraction as F
from b_joint_feasibility_dev05 import Interval,common,pair_prior,pair_control,build
from b_rounding_attainment_dev03 import cell,odds
from bc_candidate_reference import rounded
from b_structured_oracle_dev04 import STEP

class JointTests(unittest.TestCase):
    def test_intersection_endpoint(self):
        a,b=Interval(F(1),F(2),True,True),Interval(F(2),F(3),True,True)
        self.assertTrue(common([a,b])["exact_intersects"])
        c=Interval(F(2),F(3),False,True)
        self.assertTrue(common([a,c])["closure_only"])
        self.assertFalse(common([a,Interval(F(3),F(4),True,True)])["closure_intersects"])
    def test_open_irrelevant_bound(self):
        v=common([Interval(F(1),F(4),False,False),Interval(F(2),F(3),True,True)])
        self.assertTrue(v["lower_attained"] and v["upper_attained"])
    def test_prior_marginal_counterexample(self):
        r=pair_prior(F(1,2),F(1,2),F(1,2),F(53,47),1)
        self.assertTrue(r["both_marginal_but_joint_false"])
        self.assertFalse(r["pair_closure_joint"])
        self.assertEqual(r["exact_arm_membership"],{"T+":False,"T-":True})
    def test_studio_marginal_counterexample(self):
        r=pair_prior(F(4,5),F(1,2),F(3,5),F(8,3),F(22,27))
        self.assertTrue(r["both_marginal_but_joint_false"])
        self.assertEqual(r["exact_oracle"],{"T+":"4/5","T-":"11/20"})
    def test_exact_arm_implies_g_and_b(self):
        for p,lp,lm in [(F(1,2),F(21,5),F(9,25)),(F(1,4),F(2),F(1,3)),(F(3,5),F(8,3),F(22,27))]:
            x=odds(p)*lp;y=odds(p)*lm
            r=pair_prior(rounded(x/(1+x),STEP),rounded(y/(1+y),STEP),p,lp,lm)
            self.assertTrue(r["pair_exact_joint"] and r["g_compatible"] and r["b_prior_compatible"])
    def test_tie_even(self):
        r=pair_prior(F(3,20),F(1,2),F(1,2),F(1,7),1)
        self.assertFalse(r["pair_exact_joint"])
        self.assertTrue(r["pair_closure_joint"])
        r=pair_prior(F(1,10),F(1,2),F(1,2),F(1,7),1)
        self.assertTrue(r["pair_exact_joint"])
    def test_grid_check(self):
        for i in range(1,20):
            for j in range(1,20):
                for lp,lm in [(F(2),F(1,3)),(F(53,47),F(1))]:
                    a,b=F(i,20),F(j,20)
                    r=pair_prior(a,b,F(1,2),lp,lm)
                    self.assertEqual(r["pair_exact_joint"],(rounded(lp/(1+lp),STEP)==a and rounded(lm/(1+lm),STEP)==b))
    def test_control_counterexample(self):
        c=dict.fromkeys(("C1","C2","C3"),F(3,20))
        r=pair_control(F(1,4),F(3,20),c,F(6,5),F(4,5))
        self.assertTrue(r["both_marginal_but_joint_false"])
        self.assertFalse(r["closure_control_relative"])
    def test_control_relative_not_prior_absolute(self):
        c=dict.fromkeys(("C1","C2","C3"),F(3,5))
        r=pair_control(F(3,5),F(3,5),c,F(1),F(1))
        self.assertTrue(r["joint_control_relative"])
        self.assertFalse(pair_prior(F(3,5),F(3,5),F(1,2),F(1),F(1))["pair_exact_joint"])
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):pair_prior(F(1),F(1,2),F(1,2),2,F(1,3))
        with self.assertRaises(ValueError):pair_control(F(1,2),F(1,2),{},1,1)
        with self.assertRaises(ValueError):pair_prior(F(1,2),F(1,2),F(1,2),0,1)
    def test_historical_replay(self):
        d=build()
        self.assertEqual(d["counts"],dict(planned=18,prior_calculable=15,prior_both_marginal=1,prior_joint=0,prior_marginal_false_joint=1,control_calculable=12,control_both_marginal=1,control_joint=1,control_marginal_false_joint=0))
        v=next(r for r in d["blocks"] if r["prior"] and r["prior"]["both_marginal_but_joint_false"])
        self.assertEqual((v["model"],v["root"]),("1.7b","archive_mark_v1"))

if __name__=="__main__":unittest.main()

