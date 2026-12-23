from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json,unittest
from expected_frame_risk_dev109 import *
class TestExpectedRisk(unittest.TestCase):
    def test_exact_mixture_and_mgf_bound(self):
        for N in range(1,6):
            for ps in product((F(0),F(1,2),F(1)),repeat=N):
                mean=sum(ps,F(0))/N
                for n in range(1,N+1):
                    pm=mixture_pmf(ps,n)
                    self.assertEqual(sum(pm),1)
                    self.assertEqual(sum(i*p for i,p in enumerate(pm)),n*mean)
                    for z in (F(0),F(1,3),F(2,3),F(1)):
                        self.assertEqual(mgf(ps,n,z),sum(p*z**i for i,p in enumerate(pm)))
                        self.assertLessEqual(mgf(ps,n,z),(1-mean+mean*z)**n)
                    for x in range(n+1):
                        self.assertLessEqual(sum(pm[:x+1]),p_bound(n,x,mean))
    def test_null_cap(self):
        for ps in product((F(0),F(1,4),F(1,2),F(1)),repeat=4):
            mean=sum(ps,F(0))/4
            for n in range(1,5):
                pm=mixture_pmf(ps,n)
                for c in (F(1,20),F(1,4),F(1,2)):
                    if mean>=c:
                        for x in range(n+1):self.assertLessEqual(sum(pm[:x+1]),p_bound(n,x,c))
    def test_sharp_zero(self):
        for p in (F(1,20),F(1,2),F(1)):
            for N in (1,5,12):
                for n in range(1,N+1):
                    self.assertEqual(mgf([p]*N,n,0),(1-p)**n)
                    self.assertEqual(p_bound(n,0,p),(1-p)**n)
        self.assertEqual(min_sample(0,F(1,20)),59)
        self.assertFalse(gate(39,0,F(1,20)))
    def test_boundary_and_unknown(self):
        for c in (F(0),F(1,20),F(1,2),F(1)):
            for n in range(1,25):
                bounds=[p_bound(n,x,c) for x in range(n+1)]
                self.assertEqual(bounds,sorted(bounds))
                self.assertTrue(all(0<=b<=1 for b in bounds))
        self.assertEqual(missing(59,0,1,F(1,20))['status'],'unresolved')
    def test_design_minimum(self):
        for r in report()['design_minima']:
            n=r['min_sufficient_n'];x=r['x'];c=F(r['cap'])
            self.assertTrue(gate(n,x,c));self.assertTrue(all(not gate(j,x,c) for j in range(max(1,x),n)))
    def test_no_independence_witness(self):
        self.assertGreater(F(9,10),F(1,20))
        self.assertEqual(p_bound(100,0,F(1,10)),F(9,10)**100)
        self.assertLess(p_bound(100,0,F(1,10)),F(1,20))
    def test_strict_input(self):
        for f in (lambda:p_bound(0,0,F(1,20)),lambda:p_bound(10,11,F(1,20)),lambda:p_bound(10,0,.05),lambda:mgf([F(1,2)],2,1),lambda:gate(True,0,F(1,20)),lambda:missing(5,2,4,F(1,20))):
            with self.assertRaises(ValueError):f()
    def test_receipt_replay(self):
        self.assertEqual(json.loads((Path(__file__).parent/'evidence/v36_dev109_expected_risk_reference.json').read_bytes()),report())
