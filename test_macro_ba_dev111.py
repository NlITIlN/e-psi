from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,unittest
from macro_ba_dev111 import *
class TestMacroBA(unittest.TestCase):
    def test_exact_bracket(self):
        for n in range(1,31):
            for x in range(n+1):
                for a in (F(1,20),F(1,80),F(1,2)):
                    l,h=cp_lower_bracket(n,x,a,100)
                    self.assertTrue(0<=l<=h<=1 and h-l<=F(1,100))
                    self.assertTrue(cp_accepts(n,x,l,bound='lower',tail=a))
                    if l<h:self.assertFalse(cp_accepts(n,x,h,bound='lower',tail=a))
                    elif x:self.assertEqual(binomial_tail(n,x,l,upper=True),a)
        self.assertEqual(cp_lower_bracket(1,1,F(1,2),100),(F(1,2),F(1,2)))
    def test_grid_refines(self):
        for n,x in ((5,2),(40,30),(40,40),(1,0)):
            l,h=cp_lower_bracket(n,x,F(1,80),100)
            ll,hh=cp_lower_bracket(n,x,F(1,80),10000)
            self.assertTrue(l<=ll<=hh<=h)
    def test_marginal_exact_coverage(self):
        for n in range(1,16):
            bounds=[cp_lower_bracket(n,x,F(1,80),100)[0] for x in range(n+1)]
            for p in (F(0),F(1,5),F(1,2),F(4,5),F(1)):
                bad=[x for x,b in enumerate(bounds) if b>p]
                tail=binomial_tail(n,min(bad),p,upper=True) if bad else F(0)
                self.assertLessEqual(tail,F(1,80))
    def test_examples(self):
        d=report()['cases']
        self.assertEqual(d['imbalanced_micro_not_macro']['descriptive_micro_accuracy_range'],['9/10','9/10'])
        self.assertEqual(d['imbalanced_micro_not_macro']['descriptive_macro_BA_range'],['1/4','1/4'])
        r=d['one_class_below_floor_macro_can_pass']
        self.assertEqual(r['status'],'conditional_robust_pass');self.assertFalse(r['all_classes_worst_lower_ge_target'])
        self.assertEqual(d['classwise_all_correct']['status'],'conditional_robust_pass')
        self.assertEqual(d['unknown_completion']['status'],'unresolved_verdicts')
    def test_missing_monotonic_and_allocation(self):
        for a,b in product(range(5),repeat=2):
            rows=rows_from([(5,a,1),(5,b,1)])
            r=evaluate(rows,target=F(1,2))
            self.assertLessEqual(r['worst_ba_lower_bracket'][0],r['favorable_ba_lower_bracket'][0])
        rows=rows_from([(5,4,0)]*4);rows[0]['alpha']='1/20'
        with self.assertRaises(ValueError):evaluate(rows)
        rows=rows_from([(0,0,0),(5,5,0)])
        with self.assertRaises(ValueError):evaluate(rows)
    def test_numerical_boundary(self):
        # Exactly .5 CP bound for one successful trial at alpha .5 each,
        # not allowed with a total alpha of .5, so use alpha .8 and .4 each.
        rows=[{'class_id':'a','n':1,'correct':1,'unknown':0,'alpha':'2/5'},{'class_id':'b','n':1,'correct':1,'unknown':0,'alpha':'2/5'}]
        self.assertEqual(evaluate(rows,target=F(2,5),alpha=F(4,5),grid=3)['status'],'unresolved_bound_or_verdicts')
        self.assertEqual(evaluate(rows,target=F(2,5),alpha=F(4,5),grid=5)['status'],'conditional_robust_pass')
    def test_receipt_replay(self):
        self.assertEqual(json.loads((Path(__file__).parent/'evidence/v36_dev111_macro_ba_reference.json').read_bytes()),report())
