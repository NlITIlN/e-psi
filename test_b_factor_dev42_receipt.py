import unittest
from b_factor_dev42_receipt import replay,read,PATH
from fractions import Fraction as F
class BFactorReceipt(unittest.TestCase):
    def test_exact_replay(self):
        d=replay(read(PATH));g=d['summary']['groups']
        self.assertEqual(sum(r['transport_ok'] for r in g.values()),72)
        self.assertEqual([g[k]['grid_valid'] for k in ('1.7b:grid','8b:grid','1.7b:stats','8b:stats')],[18,18,14,18])
        self.assertEqual([g[k]['oracle_match'] for k in ('1.7b:grid','8b:grid','1.7b:stats','8b:stats')],[6,0,0,0])
        self.assertFalse(d['scientific_acceptance'])
    def test_no_true_arm_success_and_pair_counts(self):
        d=replay(read(PATH));r=d['summary']['rows']
        self.assertTrue(all(x['probe']['oracle_match'] is not True for x in r if x['arm'] in ('T+','T-')))
        self.assertEqual({x['delta_abs_grid'] for x in r if x['model']=='8b' and x['condition']=='grid'},{'0'})
        q=[F(x['delta_abs_grid']) for x in r if x['model']=='1.7b' and x['condition']=='stats']
        self.assertEqual(sum(q)/len(q),F(-17,200))
        q=[F(x['delta_abs_grid']) for x in r if x['model']=='8b' and x['condition']=='stats']
        self.assertEqual(sum(q)/len(q),F(2,45))