"""Exact finite correspondence for conditional CP coverage; not empirical validation."""
from fractions import Fraction as F
from math import comb
from itertools import product
import unittest
from r13_exact_reference import binomial_tail,cp_accepts

def masses(n,p):
    return [F(comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)]

def recursive_cdf(n,k,p):
    row=[F(1)]*(k+1)
    for _ in range(n):
        row=[(1-p)*row[i]+(p*row[i-1] if i else 0) for i in range(k+1)]
    return row[k]

class TestFormalF13(unittest.TestCase):
    def test_exact_tails_coverage_and_recursion(self):
        points=(F(0),F(1,40),F(1,10),F(1,3),F(1,2),F(3,4),F(39,40),F(1))
        levels=((F(1,40),F(1,40)),(F(1,20),F(0)),(F(0),F(1,20)),(F(1,10),F(1,5)),(F(1,2),F(1,2)))
        comparisons=coverages=0
        for n,p in product(range(1,25),points):
            w=masses(n,p)
            self.assertEqual(sum(w),1)
            lo=[];hi=[]
            for k in range(n+1):
                a=binomial_tail(n,k,p,upper=False)
                b=binomial_tail(n,k,p,upper=True)
                self.assertEqual(a,sum(w[:k+1]))
                self.assertEqual(b,sum(w[k:]))
                self.assertEqual(a,recursive_cdf(n,k,p))
                self.assertEqual(b,recursive_cdf(n,n-k,1-p))
                self.assertEqual(a+b,1+w[k])
                lo.append(a);hi.append(b);comparisons+=5
            for alpha,beta in levels:
                lbad=sum(v for k,v in enumerate(w) if lo[k]<alpha)
                ubad=sum(v for k,v in enumerate(w) if hi[k]<beta)
                cover=sum(v for k,v in enumerate(w) if lo[k]>=alpha and hi[k]>=beta)
                self.assertLessEqual(lbad,alpha)
                self.assertLessEqual(ubad,beta)
                self.assertGreaterEqual(cover,1-alpha-beta)
                coverages+=1
        print('F13 exact tail identities',comparisons,'conditional coverage cases',coverages)

    def test_exact_equality_and_dependence_counterexample(self):
        a=F(1,40)
        # Exact boundary: gate meets floor/cap AND true parameter is in closed CP set.
        for k,p,bound,upper_tail in ((1,a,'lower',True),(0,1-a,'upper',False)):
            self.assertEqual(binomial_tail(1,k,p,upper=upper_tail),a)
            self.assertTrue(cp_accepts(1,k,p,bound=bound,tail=a))
            self.assertGreaterEqual(binomial_tail(1,k,p,upper=False),a)
            self.assertGreaterEqual(binomial_tail(1,k,p,upper=True),a)
        # One fair Bernoulli reused six times: K is 0 or 6, NOT Bin(6,1/2).
        p=F(1,2);n=6
        self.assertEqual(binomial_tail(n,0,p,upper=False),F(1,64))
        self.assertEqual(binomial_tail(n,6,p,upper=True),F(1,64))
        event=lambda k: binomial_tail(n,k,p,upper=False)>=a and binomial_tail(n,k,p,upper=True)>=a
        self.assertEqual(sum(F(1,2) for k in (0,6) if event(k)),0)
        self.assertEqual(sum(v for k,v in enumerate(masses(n,p)) if event(k)),F(31,32))
        print('F13 equality guards',2,'dependent coverage',0,'iid binomial coverage',F(31,32))

if __name__=='__main__':unittest.main()
