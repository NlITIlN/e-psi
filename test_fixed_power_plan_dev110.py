from fractions import Fraction as F
from pathlib import Path
import json,unittest
from fixed_power_plan_dev110 import *
class TestPower(unittest.TestCase):
    def test_pilot_minima(self):
        for n in range(1,29):self.assertFalse(cp_accepts(n,0,F(1,10),bound='upper'))
        self.assertTrue(cp_accepts(29,0,F(1,10),bound='upper'))
        for n in range(1,5):self.assertFalse(cp_accepts(n,n,F(1,2),bound='lower'))
        self.assertTrue(cp_accepts(5,5,F(1,2),bound='lower'))
    def test_tpr_tail_by_direct_enumeration(self):
        for n in range(1,40):
            for q in (F(1,2),F(3,4),F(4,5)):
                d=design(29,n,F(1,50),q)
                passing=[x for x in range(n+1) if cp_accepts(n,x,F(1,2),bound='lower')]
                self.assertEqual(d['min_tp'],min(passing) if passing else None)
                self.assertEqual(d['ppos'],binomial_tail(n,min(passing),q,upper=True) if passing else 0)
    def test_iut_and_margins(self):
        # Marginal null gate false-pass <=alpha. Composite IUT pass is subset
        # of whichever component null is true, requiring no cross-gate independence.
        for n in range(1,60):
            self.assertLessEqual(design(n,n,F(1,10),F(1))['pneg'],F(1,20))
            self.assertLessEqual(design(n,n,F(0),F(1,2))['ppos'],F(1,20))
        d=design(29,5,F(1,50),F(3,4))
        self.assertLess(d['independent_joint_power'],F(4,5))
        self.assertLessEqual(d['dependence_lower'],d['independent_joint_power'])
    def test_optimize_minima(self):
        for row in report()['hypothetical_power_scenarios']:
            opt=row['optimum'];self.assertIsNotNone(opt)
            n1,n2=opt['nneg'],opt['npos'];p,q=F(row['true_fpr']),F(row['true_tpr'])
            key='dependence_lower' if row['dependence_robust'] else 'independent_joint_power'
            self.assertGreaterEqual(F(opt[key]),F(row['target']))
            # Independent verification: all smaller total sizes fail.
            for a in range(1,n1+n2):
                for b in range(1,n1+n2-a):
                    if a<=200 and b<=200:self.assertLess(design(a,b,p,q)[key],F(row['target']))
    def test_four_class_sufficient(self):
        n=per_class_all_correct(4)
        self.assertEqual(n,20)
        self.assertFalse(cp_accepts(n-1,n-1,F(4,5),bound='lower',tail=F(1,80)))
        self.assertTrue(cp_accepts(n,n,F(4,5),bound='lower',tail=F(1,80)))
    def test_receipt_replay(self):
        self.assertEqual(json.loads((Path(__file__).parent/'evidence/v36_dev110_fixed_power_plan.json').read_bytes()),report())
