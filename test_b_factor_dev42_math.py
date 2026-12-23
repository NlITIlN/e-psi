import unittest
from b_factor_dev42_math import measure,compare
from fractions import Fraction as F
class BFactorMath(unittest.TestCase):
    def test_grid_separate_from_numeric(self):
        k={'grid':'4/5','exact':'14/17'}
        z=measure(F('0.81'),k)
        self.assertFalse(z['grid']);self.assertIsNone(z['oracle_match'])
        self.assertEqual(z['abs_grid'],'1/100');self.assertEqual(z['abs_exact'],'23/1700')
        y=measure(F('0.80'),k);self.assertTrue(y['oracle_match']);self.assertEqual(y['abs_exact'],'2/85')
    def test_missing_and_matched(self):
        plan=[dict(dispatch_id='i',baseline_dispatch_id='b',model='m',condition='grid',arm='T+',seed=1)]
        key=[dict(dispatch_id='i',grid='4/5',exact='14/17')]
        old={'b':dict(status='ok',text='Probability: 0.81')}
        x=compare(plan,key,old,{})
        self.assertIsNone(x['rows'][0]['delta_abs_grid']);self.assertEqual(x['groups']['m:grid']['paired_numeric'],0)
        x=compare(plan,key,old,{'i':dict(status='ok',text='Probability: 0.80')})
        self.assertEqual(x['rows'][0]['delta_abs_grid'],'-1/100')
        self.assertEqual(x['rows'][0]['delta_abs_unrounded_exact'],'1/100')
        self.assertEqual(x['groups']['m:grid']['grid_abs_improved'],1)