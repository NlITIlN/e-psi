from fractions import Fraction as F
from pathlib import Path
from math import comb
import json,unittest
from finite_frame_fpr_dev106 import lower_tail,upper_count,min_sample,missing_sensitivity
from stratified_frame_fpr_dev107 import cdf,envelope,upper
D=json.loads((Path(__file__).parent/'evidence/v36_dev108_team_review_receipt.json').read_bytes())
class TestReview(unittest.TestCase):
    def test_exact_boundary_and_strict_cap(self):
        checks=D['independent_checks']
        for K,ns,key in [(6,((38,0),(39,0),(57,1),(58,1)),'K6_boundary_fractions'),(5,((44,0),(45,0),(64,1),(65,1)),'K5_strict_boundary_fractions')]:
            ts=[lower_tail(100,K,n,x) for n,x in ns]
            self.assertEqual(list(map(str,ts)),checks[key]); self.assertTrue(ts[0]>F(1,20)>=ts[1] and ts[2]>F(1,20)>=ts[3])
        self.assertEqual([min_sample(100,x,F(1,20)) for x in (0,1)],[39,58])
        self.assertEqual([next(n for n in range(max(1,x),101) if lower_tail(100,5,n,x)<=F(1,20)) for x in (0,1)],[45,65])
    def test_qwen_unreduced_numerators(self):
        self.assertEqual([lower_tail(100,6,n,x)*comb(100,6) for n,x in ((38,0),(39,0),(57,1),(58,1))],[61474519,55525372,60964540,54584530])
        self.assertEqual([lower_tail(100,5,n,x)*comb(100,5) for n,x in ((39,0),(44,0),(45,0),(64,1),(65,1))],[5949147,3819816,3478761,4146912,3728032])
        self.assertEqual(lower_tail(100,6,39,1)*comb(100,6),287542105)
    def test_monotonic_not_strict_and_unresolved(self):
        self.assertEqual(lower_tail(4,0,2,1),lower_tail(4,1,2,1))
        r=missing_sensitivity(100,39,0,1,F(1,20))
        self.assertEqual(r['status'],'unresolved');self.assertEqual(r['upper_count_range'],[5,9])
    def test_stratified_counterexamples(self):
        self.assertEqual(lower_tail(20,6,10,0),F(7,1292))
        self.assertEqual((upper_count(20,10,0),upper_count(20,10,1)),(3,6))
        self.assertEqual(cdf(((10,9),(10,1)),(0,6),0),F(2,5))
        self.assertEqual(upper(((10,9),(10,1)),0),9)
        self.assertEqual(upper_count(100,50,0),4)
        self.assertEqual(upper(((50,50),(50,0)),0),50)
        p,w,_=envelope(((50,20),(50,19)),6,0)
        self.assertEqual((p,w),(F(78213,1612100),(2,4)))
        self.assertGreater(p,cdf(((50,20),(50,19)),(0,6),0))
    def test_stochastic_not_fixed(self):
        self.assertGreater(F(94,100)**39,F(1,20))
        self.assertGreater(F(9,10)**20+20*F(1,10)*F(9,10)**19,F(1,20))
        self.assertEqual(1-F(99,100)**3,F(29701,1000000))
    def test_metadata(self):
        self.assertEqual({p['provider'] for p in D['providers']},{'Qwen','DeepSeek','Gemini AI Studio'})
        self.assertTrue(all(p['status']=='complete' for p in D['providers']))
        self.assertTrue(D['all_3_received'])
        self.assertFalse(any(D[k] for k in ('scientific_admission','scientific_acceptance','model_training','calibration_access','holdout_access')))
