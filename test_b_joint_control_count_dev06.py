from fractions import Fraction as F
import unittest,itertools
from b_joint_control_count_dev06 import pair_control_m
from b_joint_feasibility_dev05 import pair_control,Interval,common
from b_rounding_attainment_dev03 import cell,odds
from bc_candidate_reference import rounded
from b_structured_oracle_dev04 import STEP
class VariableControlTests(unittest.TestCase):
    def test_existing_three_exact_parity(self):
        for a,b,c in itertools.product((F(3,20),F(1,4),F(1,2),F(3,5),F(17,20)),repeat=3):
            controls={"C1":c,"C2":c,"C3":c}
            new=pair_control_m(a,b,controls,F(6,5),F(4,5))
            self.assertEqual(new.pop("control_count"),3)
            self.assertEqual(new,pair_control(a,b,controls,F(6,5),F(4,5)))
    def test_known_witness_multiple_counts(self):
        choices=[[F(1,2)],[F(2,5),F(3,5)],[F(2,5),F(1,2),F(3,5)],[F(2,5),F(3,5),F(7,20),F(13,20)]]
        for c in choices:
            pr=F(1)
            for x in c:pr*=odds(x)
            self.assertEqual(pr,F(1))
            lp,lm=F(2),F(1,3)
            r=pair_control_m(rounded(lp/(1+lp),STEP),rounded(lm/(1+lm),STEP),{f"c{i}":x for i,x in enumerate(c)},lp,lm)
            self.assertTrue(r["joint_control_relative"])
            self.assertEqual(r["control_count"],len(c))
    def test_tied_odd_endpoint_multiple_counts(self):
        for m in (1,2,3,4,5):
            r=pair_control_m(F(3,20),F(1,10),{f"C{i}":F(1,10) for i in range(m)},1,1)
            self.assertTrue(r["closure_control_relative"])
            self.assertFalse(r["joint_control_relative"])
    def test_tied_intersection_three_constraints(self):
        self.assertTrue(common([Interval(F(1),F(2),True,True),Interval(F(2),F(4),True,True),Interval(F(2),F(3),True,True)])["exact_intersects"])
        self.assertFalse(common([Interval(F(1),F(2),True,True),Interval(F(2),F(4),True,True),Interval(F(2),F(3),False,True)])["exact_intersects"])
    def test_independent_membership_of_intersection(self):
        grid=(F(3,20),F(1,4),F(1,2),F(3,5))
        for m in (1,2,4):
            for a,b,c in itertools.product(grid,repeat=3):
                ctr={f"c{i}":c for i in range(m)}
                lp,lm=F(2),F(1,3);r=pair_control_m(a,b,ctr,lp,lm)
                intervals=[]
                for q,lr in ((a,lp),(b,lm),(c,F(1))):
                    l,h,closed=cell(q);intervals.append(((odds(l)/lr)**m,(odds(h)/lr)**m,closed))
                lo=max(x[0] for x in intervals);hi=min(x[1] for x in intervals)
                feasible=lo<hi or (lo==hi and all((x<lo<y) or (closed and lo in (x,y)) for x,y,closed in intervals))
                self.assertEqual(r["joint_control_relative"],feasible)
    def test_invalid_inputs(self):
        for ctrl in ({},{"T+":F(1,2)},{"C":0.5}):
            with self.assertRaises((ValueError,TypeError)):pair_control_m(F(1,2),F(1,2),ctrl,1,1)
if __name__=="__main__":unittest.main()
