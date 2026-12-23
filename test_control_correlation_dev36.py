import unittest
from fractions import Fraction as F
from control_correlation_dev36 import moments,optimum,checks
class ControlCorrelationDev36(unittest.TestCase):
    def test_exact_independent_original(self):
        self.assertEqual(optimum(F(0)),(3,4))
        self.assertEqual(moments(F(0),3)['objective'],F(15,2))
        self.assertEqual(moments(F(0),3)['bias_correlation'],F(2,5))
    def test_dependence_thresholds(self):
        self.assertEqual(optimum(F(1,4)),(2,3))
        self.assertEqual(optimum(F(5,8)),(1,2))
        self.assertEqual(optimum(F(1)),(1,))
        self.assertEqual(moments(F(1,2),3)['control_mean_variance'],F(2,3))
        self.assertEqual(moments(F(1,2),3)['bias_correlation'],F(4,7))
        self.assertEqual(moments(F(1,2),3)['objective'],F(21,2))
        self.assertEqual(moments(F(1,2),2)['objective'],F(10))
    def test_exact_fixtures(self):
        r=checks();self.assertEqual((r['rho_grid_cases'],r['explicit_covariance_checks']),(1001,5005))
        self.assertIsNone(r['observed_rho'])
        self.assertFalse(r['production_policy_changed'])
    def test_validation(self):
        for r,m in ((0.5,3),(F(-1,4),3),(F(2),3),(F(1,3),0),(F(1,3),True)):
            with self.assertRaises(ValueError):moments(r,m)
    def test_symbolic_thresholds_and_receipt(self):
        import sympy as s
        from pathlib import Path
        from b_runner_dev01 import canonical
        m=s.symbols('m',positive=True);rho=s.symbols('rho',real=True)
        j=lambda m:(6+m)*(s.Rational(1,2)+rho+(1-rho)/m)
        d=s.factor(j(m+1)-j(m))
        self.assertEqual(s.simplify(d-(s.Rational(1,2)+rho-6*(1-rho)/(m*(m+1)))),0)
        self.assertEqual([s.solve(d.subs(m,k),rho) for k in (1,2,3)],[[s.Rational(5,8)],[s.Rational(1,4)],[0]])
        p=Path(__file__).parent/'evidence/v36_control_correlation_dev36_2026-12-23.json'
        self.assertEqual(p.read_bytes(),canonical(checks()))
