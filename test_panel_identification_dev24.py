import unittest
from fractions import Fraction as F
from panel_identification_dev24 import checks,auc,panel,panel_interval,bayes_ba
class PanelDev24(unittest.TestCase):
    def test_exact_fixtures(self):
        d=checks();self.assertEqual((d['tv_distribution_pairs'],d['exhaustive_classifiers'],d['panel_box_fixtures']),(1476,21502,3375));self.assertEqual(d['independent_two_pointwise_95_joint'],'361/400')
    def test_tv_bounds(self):
        self.assertEqual(bayes_ba([F(1,2),F(1,2)],[F(1,2),F(1,2)]),F(1,2));self.assertEqual(bayes_ba([F(1),F(0)],[F(0),F(1)]),F(1))
    def test_panel_missing_and_orientation(self):
        self.assertIsNone(auc([], [F(1)]));self.assertIsNone(panel([None,F(1)]));self.assertEqual(auc([F(0),F(1)],[F(1),F(1)]),F(3,4));self.assertEqual(panel([F(1,10)]),1);self.assertEqual(panel([F(9,10)]),F(1,5))
    def test_marginal_outer_set(self):
        r=panel_interval([(F(3,5),F(9,10))]*2);self.assertEqual(r,(F(1,5),F(4,5)));self.assertEqual({panel(x) for x in [(F(3,5),F(9,10)),(F(9,10),F(3,5))]},{F(1,5)})
