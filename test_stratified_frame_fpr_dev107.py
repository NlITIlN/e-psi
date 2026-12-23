import itertools,json,unittest
from pathlib import Path
from stratified_frame_fpr_dev107 import *
class TestStratified(unittest.TestCase):
    def test_strata_convolution_brute(self):
        for N1,N2 in itertools.product(range(1,5),repeat=2):
            for n1,n2 in itertools.product(range(N1+1),range(N2+1)):
                if not n1+n2:continue
                rows=((N1,n1),(N2,n2))
                samples=list(itertools.product(itertools.combinations(range(N1),n1),itertools.combinations(range(N2),n2)))
                for k1,k2 in itertools.product(range(N1+1),range(N2+1)):
                    xs=[sum(i<k1 for i in a)+sum(j<k2 for j in b) for a,b in samples]
                    for x in range(n1+n2+1):
                        self.assertEqual(cdf(rows,(k1,k2),x),F(sum(v<=x for v in xs),len(xs)))
    def test_coverage_and_monotonicity(self):
        for N1,N2 in itertools.product(range(1,5),repeat=2):
            for n1,n2 in itertools.product(range(N1+1),range(N2+1)):
                if not n1+n2:continue
                rows=((N1,n1),(N2,n2));n=n1+n2;N=N1+N2
                U=[upper(rows,x) for x in range(n+1)]
                self.assertEqual(U,sorted(U))
                for x in range(n+1):
                    vals=[envelope(rows,K,x)[0] for K in range(N+1)]
                    self.assertEqual(vals,sorted(vals,reverse=True))
                for k1,k2 in itertools.product(range(N1+1),range(N2+1)):
                    bad=[x for x in range(n+1) if U[x]<k1+k2]
                    p=cdf(rows,(k1,k2),max(bad)) if bad else F(0)
                    self.assertLessEqual(p,F(1,20))
    def test_single_stratum(self):
        from finite_frame_fpr_dev106 import upper_count
        for N in range(1,12):
            for n in range(1,N+1):
                for x in range(n+1):self.assertEqual(upper(((N,n),),x),upper_count(N,n,x))
    def test_unequal_quota_counterexample(self):
        rows=((50,38),(50,1)); self.assertEqual(cdf(rows,(0,6),0),F(22,25))
        self.assertEqual(envelope(rows,6,0)[0],F(22,25))
        self.assertFalse(decision(rows,0,F(1,20)));self.assertTrue(pooled_gate(100,39,0,F(1,20)))
    def test_zero_sample_and_equal_fraction(self):
        self.assertEqual(envelope(((50,39),(50,0)),6,0)[0],1)
        self.assertEqual(cdf(((2,1),(2,1)),(2,0),0),0)
        self.assertEqual(lower_tail(4,2,2,0),F(1,6))
    def test_inversion_and_missing(self):
        for rows in (((5,2),(4,1)),((4,4),(3,3)),((4,2),(3,0))):
            N=sum(N for N,n in rows);n=sum(n for N,n in rows)
            for x in range(n+1):
                for cap in (F(0),F(1,5),F(1,2),F(1)):
                    self.assertEqual(decision(rows,x,cap),F(upper(rows,x),N)<=cap)
                    for u in range(n-x+1):
                        gates=[decision(rows,j,cap) for j in range(x,x+u+1)]
                        self.assertEqual(missing(rows,x,u,cap)['status'],'robust_pass' if all(gates) else 'unresolved' if any(gates) else 'criterion_not_met')
    def test_cap_fails_closed(self):
        with self.assertRaisesRegex(ValueError,'resource cap'):envelope(((20,5),(20,5)),5,0,max_allocations=1)
        with self.assertRaises(ValueError):plan(((5,0),(5,0)))
        with self.assertRaises(ValueError):decision(((5,1),),0,.05)
    def test_receipt_replay(self):
        self.assertEqual(json.loads((Path(__file__).parent/'evidence/v36_dev107_stratified_frame_reference.json').read_bytes()),json.loads(json.dumps(report())))
