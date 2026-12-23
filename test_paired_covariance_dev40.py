import unittest
from fractions import Fraction as F
from paired_covariance_dev40 import moments,direct,optimal_all_m,gaussian_info,checks
class PairCovarianceDev40(unittest.TestCase):
    def test_exact_fixtures(self):
        r=checks();self.assertEqual(r['matrix_fixtures'],3750)
        self.assertEqual(r['fisher_fixtures'],360);self.assertEqual(r['no_finite_minimizer_infimum'],'1/2')
        self.assertEqual(r['upward_shift_minimizer'],[4]);self.assertEqual(r['upward_shift_objective'],'35/8')
        self.assertFalse(r['production_policy_changed'])
    def test_fisher(self):
        self.assertEqual(gaussian_info(F(1,4),3),F(27,64))
        self.assertEqual(gaussian_info(F(1,2),3),F(1,3))
        with self.assertRaises(ValueError):gaussian_info(F(1),3)
    def test_zero_and_finite_only(self):
        self.assertIsNone(moments(F(1),F(1),F(1),F(1),2)['bias_corr'])
        self.assertEqual(optimal_all_m(F(0),F(0),F(1,4),F(0))['status'],'not_all_m_psd')
        self.assertTrue(moments(F(0),F(0),F(1,4),F(0),2)['psd'])
        self.assertFalse(moments(F(0),F(0),F(1,4),F(0),3)['psd'])