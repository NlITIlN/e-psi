import unittest
from fractions import Fraction as F
from b_new_structure_dev07 import *
class NewStructureTests(unittest.TestCase):
    def test_urn(self):
        self.assertEqual(two_red_probability(4,2),F(2,5));self.assertEqual(two_red_probability(3,3),F(1,5))
        d=candidate_urn()
        self.assertEqual((d["T+"]["exact"],d["T-"]["exact"]),("6/13","9/37"))
        self.assertEqual((d["T+"]["grid"],d["T-"]["grid"]),("9/20","1/4"))
    def test_without_replacement_not_independent(self):
        self.assertNotEqual(two_red_probability(4,2),F(4,6)**2)
        for a in range(6):
            for b in range(6):
                if a+b>=2:self.assertEqual(two_red_probability(a,b),F(a*(a-1),(a+b)*(a+b-1)))
    def test_triangle(self):
        self.assertEqual(triangular_tail(F(3,4)),(F(7,16),F(1,16)))
        d=candidate_triangle();self.assertEqual((d["T+"]["exact"],d["T-"]["exact"]),("14/17","2/7"))
        self.assertEqual((d["T+"]["grid"],d["T-"]["grid"]),("4/5","3/10"))
    def test_tail_endpoints_monotone(self):
        seq=[triangular_tail(F(i,16)) for i in range(17)]
        self.assertEqual(seq[0],(1,1));self.assertEqual(seq[-1],(0,0))
        self.assertTrue(all(x[0]>=y[0] and x[1]>=y[1] for x,y in zip(seq,seq[1:])))
        self.assertTrue(all(h>=a for h,a in seq))
if __name__=="__main__":unittest.main()
