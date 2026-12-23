"""Fixed-multiset uniform-index exact check of rank risk; no empirical exchangeability."""
from fractions import Fraction as F
from itertools import product
import unittest
from r13_calibration_contract import finite_threshold,marginal_rank

class TestFormalF16(unittest.TestCase):
    def test_exact_uniform_index_profile(self):
        cases=blocked=conditional_one=0
        values=('early',F(-1),F(0),F(2))
        for N in range(2,7):
            for xs in product(values,repeat=N):
                full=sorted(x for x in xs if x!='early');nf=len(full)
                for k in range(1,N+1):
                    opened=0;joint=F(0);strict=F(0)
                    for i,x in enumerate(xs):
                        cal=xs[:i]+xs[i+1:]
                        got=finite_threshold(cal,k,smoothed=True)
                        raw=finite_threshold(cal,k,smoothed=False)
                        self.assertEqual(got is None,raw is None)
                        if got is None:continue
                        opened+=1
                        t,gamma=got
                        strict_here=F(1) if x=='early' or x>t else F(0)
                        joint+=strict_here if strict_here else gamma if x==t else F(0)
                        strict+=strict_here
                    if nf<k:
                        self.assertEqual((opened,joint,strict),(0,0,0))
                        blocked+=1
                    else:
                        t=full[k-1]
                        above=N-nf+sum(x>t for x in full)
                        self.assertEqual((opened,joint,strict),(N if nf>k else N-nf,N-k,above))
                        self.assertLessEqual(strict,joint)
                        self.assertLessEqual(joint,opened)
                        if nf==k and opened:
                            self.assertEqual(joint/opened,1)
                            conditional_one+=1
                    cases+=1
        print('F16 fixed multiset rank cases',cases,'globally blocked',blocked,'boundary conditional one',conditional_one)

    def test_exact_ceil_and_counterexample(self):
        count=0
        for n,q in product(range(1,302),(F(1,100),F(1,20),F(1,5),F(1,3),F(1,2),F(9,10))):
            N=n+1;k=marginal_rank(n,q)
            self.assertTrue(1<=k<=N)
            self.assertLessEqual(N*(1-q),k)
            self.assertLess(k-1,N*(1-q))
            self.assertLessEqual(F(N-k,N),q)
            count+=1
        xs=(F(0),F(1),F(2),F(3),F(4),'early')
        # Only the held-out early index admits calibration at rank 5.
        outcomes=[finite_threshold(xs[:i]+xs[i+1:],5,smoothed=True) for i in range(6)]
        self.assertEqual(sum(v is not None for v in outcomes),1)
        self.assertIsNotNone(outcomes[-1])
        print('F16 ceil rank checks',count,'explicit boundary joint',F(1,6),'conditional',1)

if __name__=='__main__':unittest.main()
