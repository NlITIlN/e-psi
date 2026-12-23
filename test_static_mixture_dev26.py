import unittest
from fractions import Fraction as F
from static_mixture_dev26 import checks,group,mixture
class StaticMixtureDev26(unittest.TestCase):
    def test_exact_fixtures(self):
        d=checks();self.assertEqual((d['group_fixtures'],d['group_assignments']),(181,4948));self.assertEqual(d['incorrect_pooled_tv'],'2/5')
    def test_missing_is_not_refusal(self):
        pts=group((0,0),0,0,1);self.assertEqual(len(pts),4);self.assertIn((None,F(1),F(0)),pts);self.assertIn((None,F(0),F(1)),pts);self.assertIn(((F(1),F(0)),F(0),F(0)),pts)
    def test_positive_weight_empty_undefined(self):
        pts=mixture([((1,0),0,0,0),((0,0),1,0,0)],(F(1,2),F(1,2)),(F(1,2),F(1,2)))
        self.assertEqual(pts,{(None,None,F(1,2),F(0))})
