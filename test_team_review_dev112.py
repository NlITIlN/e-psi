"""P4 independent exact checks; prospective mathematics, no actual admission."""
from fractions import Fraction as F
from math import comb
import unittest
from expected_frame_risk_dev109 import p_bound, min_sample
from fixed_power_plan_dev110 import design
from macro_ba_dev111 import cp_lower_bracket, evaluate, rows_from
from finite_frame_fpr_dev106 import lower_tail, upper_count
from stratified_frame_fpr_dev107 import cdf, upper

def direct_tail(n,x,p,upper=False):
    return sum((F(comb(n,k))*p**k*(1-p)**(n-k)
                for k in (range(x,n+1) if upper else range(x+1))), F(0))

class TestTeamReview4(unittest.TestCase):
    def test_chernoff_boundary(self):
        c=F(1,20)
        for x,n in enumerate((59,113,151)):
            self.assertEqual(min_sample(x,c),n)
            for m in (n-1,n):
                z=F(19*x,m-x) if x else F(0)
                v=(1-c+c*z)**m/z**x if x else (1-c)**m
                self.assertEqual(p_bound(m,x,c),v)
            self.assertGreater(p_bound(n-1,x,c),c)
            self.assertLessEqual(p_bound(n,x,c),c)
        self.assertAlmostEqual(float(p_bound(58,0,c)),.051046868683603,13)
        self.assertAlmostEqual(float(p_bound(59,0,c)),.048494525249423,13)
        self.assertNotAlmostEqual(float(p_bound(58,0,c)),.050339,5)
        self.assertNotAlmostEqual(float(p_bound(59,0,c)),.049507,5)
    def test_iid_necessary_minima(self):
        c=F(1,20)
        for x,n in enumerate((59,93,124)):
            self.assertGreater(direct_tail(n-1,x,c),c)
            self.assertLessEqual(direct_tail(n,x,c),c)
        # Shared shock: for n>0 and x<n, all-zero mass is 1-c.
        self.assertEqual(1-c,F(19,20))
        self.assertGreater(1-c,p_bound(59,0,c))
    def test_fixed_look_gates_and_power(self):
        a=F(1,20)
        self.assertLessEqual(direct_tail(61,2,F(1,10)),a)
        self.assertGreater(direct_tail(61,3,F(1,10)),a)
        self.assertLessEqual(direct_tail(35,23,F(1,2),True),a)
        self.assertGreater(direct_tail(35,22,F(1,2),True),a)
        p=direct_tail(61,2,F(1,50));q=direct_tail(35,23,F(3,4),True)
        d=design(61,35,F(1,50),F(3,4))
        self.assertEqual((d['max_fp'],d['min_tp']),(2,23))
        self.assertEqual((d['pneg'],d['ppos']),(p,q))
        self.assertEqual(d['independent_joint_power'],p*q)
        self.assertEqual(d['dependence_lower'],p+q-1)
        self.assertGreater(d['dependence_lower'],F(4,5))
    def test_stratified(self):
        self.assertEqual(cdf(((50,38),(50,1)),(0,6),0),F(22,25))
        self.assertEqual(lower_tail(100,6,39,0),F(104371,2240700))
        self.assertEqual(upper_count(100,39,0),5)
        self.assertEqual(upper(((50,38),(50,1)),0),47)
    def test_macro_lower_exact_brackets(self):
        for x in (40,30,23):
            lo,hi=cp_lower_bracket(40,x,F(1,80))
            self.assertLessEqual(direct_tail(40,x,lo,True),F(1,80))
            self.assertGreaterEqual(direct_tail(40,x,hi,True),F(1,80))
        m=evaluate(rows_from([(40,40,0)]*3+[(40,30,0)]))
        u=evaluate(rows_from([(40,40,0)]*3+[(40,23,7)]))
        self.assertEqual(m['worst_ba_lower_bracket'],(F('0.813525'),F('0.813625')))
        self.assertFalse(m['all_classes_worst_lower_ge_target'])
        self.assertEqual(u['worst_ba_lower_bracket'],(F('0.769025'),F('0.769125')))
        self.assertEqual(u['status'],'unresolved_verdicts')
    def test_imbalanced_design_ceiling(self):
        # Even every outcome correct cannot achieve the selected macro bound.
        maxm=evaluate(rows_from([(n,n,0) for n in (90,3,3,4)]))
        self.assertLess(maxm['worst_ba_lower_bracket'][1],F(4,5))
        lo,hi=maxm['worst_ba_lower_bracket']
        self.assertLessEqual(lo,F('0.437751540971493'))
        self.assertGreaterEqual(hi,F('0.437751540971493'))
        obs=evaluate(rows_from([(90,90,0),(3,0,0),(3,0,0),(4,0,0)]))
        self.assertEqual(obs['descriptive_micro_accuracy_range'],(F(9,10),)*2)
        self.assertEqual(obs['descriptive_macro_BA_range'],(F(1,4),)*2)
    def test_within_class_clusters_not_independent_items(self):
        lo,hi=cp_lower_bracket(4,3,F(1,80))
        self.assertLessEqual(lo,F('0.15223001476808778'))
        self.assertGreaterEqual(hi,F('0.15223001476808778'))
        # 3 other valid, independent classes with 40/40 each.
        self.assertLess(evaluate(rows_from([(40,40,0)]*3+[(4,3,0)]))['worst_ba_lower_bracket'][1],F(4,5))

    def test_mgf_dominance_not_cdf_dominance(self):
        from expected_frame_risk_dev109 import mixture_pmf,mgf
        p=(F(1),F(1),F(1,2))+(F(0),)*7
        pmf=mixture_pmf(p,5)
        actual=sum(pmf[:2])
        iid=direct_tail(5,1,F(1,4))
        self.assertEqual((actual,iid),(F(23,36),F(81,128)))
        self.assertGreater(actual,iid)
        for z in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
            self.assertLessEqual(mgf(p,5,z),(F(3,4)+z/4)**5)
    def test_extreme_stratum_allocation_not_general(self):
        from stratified_frame_fpr_dev107 import envelope
        strata=((50,38),(50,1))
        self.assertEqual(cdf(strata,(0,50),0),0)
        self.assertEqual(cdf(strata,(1,49),0),F(3,625))
        self.assertGreater(envelope(strata,50,0)[0],0)
        self.assertEqual(envelope(strata,47,0)[0],F(3,50))
        self.assertEqual(envelope(strata,48,0)[0],F(1,25))
    def test_simultaneous_noncoverage_not_product_of_misses(self):
        a=F(1,80)
        any_miss=1-(1-a)**4
        all_miss=a**4
        self.assertLess(any_miss,4*a)
        self.assertGreater(any_miss,all_miss)
        self.assertEqual(all_miss,F(1,40960000))

if __name__=='__main__': unittest.main()
