import json,unittest
from fractions import Fraction as F
from itertools import product,combinations
from collections import Counter
from math import comb
from pathlib import Path
from weighted_stratified_frame_dev150 import *
D=Path(__file__).resolve().parent
class WeightedStratification(unittest.TestCase):
    def test_exact_brute_distribution_and_expectation(self):
        for N1,N2 in product(range(1,5),repeat=2):
            for n1,n2 in product(range(1,N1+1),range(1,N2+1)):
                rows=((N1,n1),(N2,n2));denom=comb(N1,n1)*comb(N2,n2)
                for k1,k2 in product(range(N1+1),range(N2+1)):
                    counts=Counter()
                    for a,b in product(combinations(range(N1),n1),combinations(range(N2),n2)):
                        t=F(N1*sum(j<k1 for j in a),n1)+F(N2*sum(j<k2 for j in b),n2);counts[t]+=1
                    brute={t:F(m,denom) for t,m in counts.items()};actual=distribution(rows,(k1,k2));self.assertEqual(actual,brute)
                    self.assertEqual(sum(t*p for t,p in actual.items()),k1+k2)
    def test_coverage_exhaustive_on_small_designs(self):
        for rows in (((2,1),(3,2)),((3,1),(4,2)),((2,2),(4,1)),((3,2),)):
            N=sum(n for n,k in rows);xs=list(product(*(range(n+1) for N,n in rows)))
            for alpha in (F(1,5),F(1,20)):
                up={stat(rows,x):upper(rows,x,alpha) for x in xs}
                for K in range(N+1):
                    for ks in allocations(tuple(N for N,n in rows),K):
                        fail=sum(p for t,p in distribution(rows,ks).items() if up[t]<K)
                        self.assertLessEqual(fail,alpha)
                for x in xs:
                    ts=[envelope(rows,K,stat(rows,x))[0] for K in range(N+1)];self.assertEqual(ts,sorted(ts,reverse=True))
    def test_counts_with_different_weights(self):
        rows=((50,38),(50,1));self.assertEqual(stat(rows,(1,0)),F(25,19));self.assertEqual(stat(rows,(0,1)),50)
        self.assertEqual(envelope(rows,6,F(0))[0],F(22,25));self.assertLess(upper(rows,(1,0)),upper(rows,(0,1)))
    def test_missing_and_census(self):
        rows=((2,2),(3,3));self.assertEqual(upper(rows,(0,1)),1)
        self.assertEqual(missing(rows,(0,0),(0,1),F(0))['status'],'unresolved')
        self.assertEqual(missing(rows,(0,0),(0,1),F(1,5))['status'],'robust_pass')
    def test_invalid_or_partial(self):
        with self.assertRaises(ValueError):stat(((50,38),(50,0)),(1,0))
        with self.assertRaises(ValueError):envelope(((3,1),(4,1)),3,F(1),max_allocations=1)
        with self.assertRaises(ValueError):distribution(((3,2),(5,3)),(1,2),max_states=1)
        with self.assertRaises(ValueError):missing(((2,1),(2,1)),(1,0),(1,0),F(1,2))
    def test_persisted_receipt(self):self.assertEqual(json.loads(json.dumps(report())),json.loads((D/'evidence/v36_dev150_weighted_stratified_frame.json').read_text(encoding='utf-8')))
if __name__=='__main__':unittest.main()
