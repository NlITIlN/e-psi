from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json,unittest
from finite_frame_fpr_dev106 import *
class TestFiniteFrame(unittest.TestCase):
    def test_pmf_bruteforce(self):
        for N in range(1,10):
            for K in range(N+1):
                for n in range(N+1):
                    subsets=list(combinations(range(N),n))
                    observed=[sum(i<K for i in s) for s in subsets]
                    for x in range(-1,n+2):
                        self.assertEqual(pmf(N,K,n,x),Q(observed.count(x),len(subsets)))
                        self.assertEqual(lower_tail(N,K,n,x),Q(sum(v<=x for v in observed),len(subsets)))
    def test_exact_coverage(self):
        for N in range(1,22):
            for n in range(1,N+1):
                U=[upper_count(N,n,x) for x in range(n+1)]
                self.assertEqual(U,sorted(U))
                for K in range(N+1):
                    self.assertLessEqual(sum((pmf(N,K,n,x) for x in range(n+1) if U[x]<K),Q(0)),Q(1,20))
                    self.assertEqual(sum((pmf(N,K,n,x) for x in range(n+1)),Q(0)),1)
    def test_inversion_and_strict_boundary(self):
        for N in range(1,15):
            for n in range(1,N+1):
                for x in range(n+1):
                    for cap in (Q(0),Q(1,20),Q(1,10),Q(1,2),Q(1)):
                        self.assertEqual(gate(N,n,x,cap),Q(upper_count(N,n,x),N)<=cap)
                    for K in range(N):
                        self.assertGreaterEqual(lower_tail(N,K,n,x),lower_tail(N,K+1,n,x))
    def test_census(self):
        for N in (1,5,26,100):
            for x in range(N+1):
                self.assertEqual(upper_count(N,N,x),x)
                self.assertEqual(gate(N,N,x,Q(1,20)),20*x<=N)
    def test_missing_sensitivity(self):
        for N in range(1,12):
            for n in range(1,N+1):
                for x in range(n+1):
                    for u in range(n-x+1):
                        r=missing_sensitivity(N,n,x,u,Q(1,5))
                        gates=[gate(N,n,k,Q(1,5)) for k in range(x,x+u+1)]
                        self.assertEqual(r['status'],'robust_pass' if all(gates) else 'unresolved' if any(gates) else 'criterion_not_met')
                        us=[upper_count(N,n,k) for k in range(x,x+u+1)]
                        self.assertEqual(r['upper_count_range'],[min(us),max(us)])
    def test_minimum_design(self):
        for r in report()['rows']:
            N,x,cap,n=r['N'],r['errors'],Q(r['cap']),r['min_fixed_sample']
            self.assertTrue(gate(N,n,x,cap))
            self.assertTrue(all(not gate(N,j,x,cap) for j in range(max(1,x),n)))
            self.assertEqual(r['iid_cp_min'],next(j for j in range(max(1,x),2000) if cp_accepts(j,x,cap,bound='upper')))
    def test_false_iid(self):
        # Census has no sampling uncertainty about fixed frame; CP asks different question.
        self.assertTrue(gate(26,26,0,Q(1,20)))
        self.assertFalse(cp_accepts(26,0,Q(1,20),bound='upper'))
        self.assertFalse(gate(26,26,2,Q(1,20)))
    def test_input_strictness_and_tiny_frame(self):
        for call in (lambda:gate(True,1,0,Q(1,20)),lambda:gate(10,0,0,Q(1,20)),lambda:gate(10,5,6,Q(1,20)),lambda:gate(10,5,0,.05),lambda:gate(10,5,0,Q(1,20),0),lambda:missing_sensitivity(10,5,2,4,Q(1,20))):
            with self.assertRaises(ValueError):call()
        self.assertIsNone(min_sample(10,1,Q(1,20)))
    def test_receipt_replay(self):
        p=Path(__file__).parent/'evidence/v36_dev106_finite_frame_reference.json'
        self.assertEqual(json.loads(p.read_bytes()),report())
