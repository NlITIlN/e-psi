"""Dev68: zero-event bound for independent heterogeneous Bernoulli opportunities."""
from fractions import Fraction as F
from itertools import product
import json,unittest

def zero_probability(ps):
 if not ps or any(type(p) is not F or not 0<=p<=1 for p in ps):raise ValueError('exact probabilities in [0,1]')
 n=len(ps);mean=sum(ps,F(0))/n
 x=F(1)
 for p in ps:x*=1-p
 return mean,x,(1-mean)**n

class TestZeroBound(unittest.TestCase):
 def test_exhaustive(self):
  for n in range(1,6):
   for ps in product([F(i,5) for i in range(6)],repeat=n):
    m,a,b=zero_probability(ps);self.assertLessEqual(a,b);self.assertEqual(zero_probability((m,)*n)[1],b)
 def test_heterogeneous(self):
  self.assertEqual(zero_probability((F(0),F(1,2),F(1))), (F(1,2),F(0),F(1,8)))
 def test_counterexample_dependence(self):
  # perfectly dependent Bernoulli cluster outcomes have marginals 1/2, but all-zero probability=1/2 not 1/32.
  self.assertGreater(F(1,2),F(1,2)**5)
 def test_exact_input(self):
  with self.assertRaises(ValueError):zero_probability((.5,))
if __name__=='__main__':unittest.main()