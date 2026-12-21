"""Exact checks for archived T20 and T22 definitions; independent implementation."""
from fractions import Fraction as F
from itertools import product
import unittest

from r13_calibration_contract import finite_threshold, marginal_rank


class StudioAuditReferences(unittest.TestCase):
    def test_t20_finite_boundary_uses_explicit_early_state(self):
        k = marginal_rank(300, "0.05")
        self.assertEqual(k, 286)
        self.assertIsNone(finite_threshold([0]*285 + ["early"]*15, k))
        self.assertEqual(finite_threshold([0]*286 + ["early"]*14, k), (0, 0))

    def test_marginal_integer_boundary_is_exact(self):
        self.assertEqual(marginal_rank(9, "0.70"), 3)
        for q in (0.7,):
            with self.assertRaises(TypeError):
                marginal_rank(9, q)

    def test_input_validation_and_tie_mass_without_policy_randomization(self):
        for v in (float("nan"), float("inf"), float("-inf"), None, True, "unknown"):
            with self.assertRaises(ValueError):
                finite_threshold([1, v], 2)
        for n in range(1,5):
            for vals in product((0,1,"early"), repeat=n):
                for k in range(1,n+2):
                    a = finite_threshold(vals,k,smoothed=True)
                    self.assertEqual(a,finite_threshold(reversed(vals),k,smoothed=True))
                    self.assertEqual(a is None,k>n-vals.count("early"))
                    if a is not None:
                        _, p = a
                        self.assertTrue(0<p<1)

    def test_t22_main_exceeds_zero_but_strategic_direction_is_not_supported(self):
        # Archived audit table; U=1 aware, U=0 unaware per repaired spec §5.2.
        adverse = tuple(F(x, 100) for x in (2,2,80,85))
        neutral = (F(2,100),)*4
        def contrasts(d):
            d00,d01,d10,d11 = d
            return (d10 + d11 - d00 - d01)/2, (d11-d01)-(d10-d00)
        ma,da=contrasts(adverse)
        mn,dn=contrasts(neutral)
        self.assertEqual((ma-mn, da-dn),(F(161,200),F(1,20)))
        self.assertGreater(ma-mn,0)
        self.assertFalse(da-dn<0)
