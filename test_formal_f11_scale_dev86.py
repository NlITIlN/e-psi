"""Finite exact correspondence for F11 scale construction, not Python semantics."""
from fractions import Fraction as F
from itertools import product
import unittest
from b_rounding_attainment_dev03 import image

class TestFormalF11(unittest.TestCase):
    def test_scale_and_integer_exponents(self):
        count=0
        nums=(F(0),F(1,2),F(-2,3),F(4,6),F(-1,5),F(2,7))
        for a,b,c in product(nums,repeat=3):
            weights=(a,b,c)
            # Independent minimal scale search, not the production math.lcm.
            s=next(k for k in range(1,211) if all((q*k).denominator==1 for q in weights))
            expected=F(2)**(a*s).numerator*F(3)**(b*s).numerator*F(5)**(c*s).numerator
            out=image({}, {}, list(zip((2,3,5),weights)))
            self.assertEqual(out['scale'],s)
            self.assertEqual(F(out['exp_scaled_target']),expected)
            self.assertEqual(F(out['exp_scaled_lower']),F(1))
            self.assertEqual(F(out['exp_scaled_upper']),F(1))
            self.assertTrue(out['lower_attained'] and out['upper_attained'])
            count+=1
        print('F11 scale and exponent combinations',count)

    def test_combined_observed_target_and_zero(self):
        count=0
        for a,b in product((F(0),F(-1,2),F(2,3),F(1,17)),(F(0),F(1,3),F(-1,5),F(1,19))):
            s=next(k for k in range(1,324) if all((q*k).denominator==1 for q in (a,b)))
            val={'x':F(1,3)} # explicit grid below uses 1/6
            out=image(val,{'x':a,'ignored':F(0)},[(2,b),(0,F(0))],step=F(1,6))
            self.assertEqual(out['scale'],s)
            self.assertEqual(F(out['exp_scaled_point']),F(1,2)**(a*s).numerator)
            self.assertEqual(F(out['exp_scaled_target']),F(2)**(b*s).numerator)
            count+=1
        empty=image({}, {})
        self.assertEqual(empty['scale'],1)
        self.assertTrue(empty['exact_contains_target'])
        print('F11 combined observed/target combinations',count,'empty',1)

if __name__=='__main__':unittest.main()
