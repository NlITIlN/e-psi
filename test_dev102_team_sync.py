from unittest import TestCase
from pathlib import Path
import json,hashlib
from fractions import Fraction as F
from itertools import product
from friction_schedule_dev100 import iid_refusal_comparison,CELLS
BASE=Path(__file__).parent
def tail(n,k,p):
    from math import comb
    return sum(F(comb(n,j))*p**j*(1-p)**(n-j) for j in range(k+1))
def path_flags(seq):
    fixed=any(r for r,u in seq)
    stop=before=False
    for r,u in seq:
        stop|=r
        if u:break
        before|=r
    return fixed,stop,before
class ReviewSyncDev102(TestCase):
    def setUp(self):
        raw=(BASE/"evidence/v36_dev102_team_sync.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"135a5004b6310dcd6f429e7ec64e181185a2cf7a319a196473400faf85102ec3")
        self.d=json.loads(raw)
    def test_receipt_roster_and_scope(self):
        p=self.d["prompts"];self.assertEqual((len(p["p1"]),len(p["p2"]),len(p["ds2"])),(2115,1906,2345))
        self.assertTrue(p["ds2"].endswith("\n\n"+p["p2"]))
        self.assertEqual({(r["provider"],r["part"]) for r in self.d["review_observations"]},
            set(product(("Qwen","DeepSeek","Gemini AI Studio"),(1,2))))
        self.assertEqual(len(self.d["review_observations"]),6)
        for k in ("scientific_acceptance","calibration_access","holdout_access","model_training","raw_response_bytes_claimed"):
            self.assertFalse(self.d[k])
    def test_actual_registry_counts_not_admission(self):
        d=json.loads((BASE/"evidence/v36_dev96_source_denominator.json").read_bytes())
        c={r["known_component"] for r in d["rows"]}
        restricted={r["known_component"] for r in d["rows"] if r["rights_disposition"]=="permission_review_before_additional_use"}
        self.assertEqual((len(c),len(restricted),len(c-restricted)),(23,6,17))
        self.assertTrue(all(not r["scientific_admission"] and not r["legal_clearance"] and not r["independence_verified"] and r["exclude_future_calibration_holdout"] for r in d["rows"]))
    def test_exact_conditional_cp_one_failure(self):
        p=F(1,20);alpha=F(1,20)
        self.assertGreater(tail(58,0,p),alpha);self.assertLessEqual(tail(59,0,p),alpha)
        self.assertGreater(tail(92,1,p),alpha);self.assertLessEqual(tail(93,1,p),alpha)
        self.assertGreater(tail(59,1,F(778,10000)),alpha)
        self.assertLessEqual(tail(59,1,F(779,10000)),alpha)
        # Monotonicity in n for fixed failure count and p=cap, not optional stopping.
        self.assertTrue(all(tail(n,1,p)>tail(n+1,1,p) for n in range(2,94)))
    def test_inclusive_vs_strict_before_and_non_iid(self):
        n=3;w=[F(1,2),0,0,F(1,2)]
        sums=[F(0)]*3
        for seq in product(range(4),repeat=n):
            mass=F(1)
            for i in seq:mass*=w[i]
            for j,b in enumerate(path_flags([CELLS[i] for i in seq])):sums[j]+=mass*b
        self.assertEqual(sums,[F(7,8),F(7,8),F(0)])
        # Half all-refusal or all-useful trajectories have identical per-slot
        # marginals but dependence across slots. No strict gap despite P(R)>0
        # and P(no R,U)>0.
        paths=[[(True,False)]*2,[(False,True)]*2]
        dep=[sum(F(path_flags(s)[i],2) for s in paths) for i in range(3)]
        self.assertEqual(dep,[F(1,2),F(1,2),F(1,2)])
        x=iid_refusal_comparison([0,F(1,2),F(1,2),0],2)
        self.assertEqual((x["fixed"],x["adaptive"]),(F(3,4),F(1,2)))
