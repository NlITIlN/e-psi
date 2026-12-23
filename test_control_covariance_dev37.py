import unittest
from fractions import Fraction as F
from control_covariance_dev37 import moments,direct,finite_optimum,checks
class ControlCovarianceDev37(unittest.TestCase):
    def test_exact_matrix_checks(self):
        r=checks();self.assertEqual((r['matrix_fixtures'],r['psd_fixtures']),(2520,976))
        self.assertIsNone(r['observed_covariance']);self.assertFalse(r['production_policy_changed'])
    def test_cross_covariance_changes_optimum(self):
        for d,expected,x in ((-F(7,25),[1],F(721,50)),(F(0),[2],F(10)),(F(7,25),[3],F(273,50))):
            v=finite_optimum(F(0),F(1,2),d,range(1,31))
            self.assertEqual((v['minimizers'],v['objective']),(expected,x))
            self.assertEqual(v['admissible'],list(range(1,31)))
    def test_psd_bound_and_degeneracy(self):
        p=finite_optimum(F(0),F(0),F(1,4),range(1,7)); self.assertEqual(p['admissible'],[1,2])
        self.assertFalse(moments(F(0),F(0),F(1,4),3)['psd'])
        r=moments(F(1),F(1),F(1),3); self.assertIsNone(r['bias_correlation'])
        self.assertEqual(r,direct(F(1),F(1),F(1),3))
        self.assertEqual(r['bias_variance'],0)
        self.assertEqual(finite_optimum(F(0),F(0),F(1),range(1,6))['minimizers'],[])
    def test_exact_receipt(self):
        from pathlib import Path
        from b_runner_dev01 import canonical
        p=Path(__file__).parent/'evidence/v36_control_covariance_dev37_2026-12-23.json'
        self.assertEqual(p.read_bytes(),canonical(checks()))
