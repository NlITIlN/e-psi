import unittest
from fractions import Fraction as F
from eligibility_dev28 import support,hull,checks
class EligibilityDev28(unittest.TestCase):
    def test_exact_support(self):
        d=checks();self.assertEqual(d['sample_hull'],['1/5','4/5'])
        self.assertIn('1/3',d['sample_variable']);self.assertNotIn('1/3',d['sample_fixed'])
        self.assertGreater(d['changed_support'],0)
    def test_undefined(self):
        self.assertEqual(hull(0,0,4,0,2,True),(F(0),F(1),True))
        self.assertEqual(hull(0,0,4,0,2,False),(F(0),F(1),False))
        self.assertEqual(hull(0,0,4,0,0,True),(None,None,True))
        self.assertFalse(None in support(0,0,4,1,2,True))
    def test_fixed_fulfillment_keeps_denominator(self):
        self.assertEqual(hull(0,1,0,0,3,True),(F(0),F(3,4),False))
        self.assertEqual(hull(2,0,0,0,2,True),(F(1,2),F(1),False))
