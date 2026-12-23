import unittest
from a012_atomic_annotation_receipt import verify
from a012_atomic_annotation_reference import PROVIDERS
class A012ActualReviewTests(unittest.TestCase):
    def test_exact_frozen_receipt_and_agreement(self):
        d=verify()
        self.assertEqual((d["planned"],d["attempted_slots"],d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"]),(96,96,32,32,32))
        self.assertEqual((d["all_qualifying_provider_quotes_identical_by_slot"],d["identical_present_quotes_by_slot"]),(32,19))
        for p in PROVIDERS:
            c=d["per_provider"][p]
            self.assertEqual((c["qualified"],c["key_matches"],c["coverage_P"],c["coverage_M"],c["truth_S"],c["truth_C"],c["truth_U"],c["exact_unique"],c["contains_authored_witness"]),(32,32,19,13,12,5,2,19,19))
        self.assertFalse(d["human_gold"]);self.assertFalse(d["independent_sample_claimed"]);self.assertFalse(d["scientific_acceptance"])
        self.assertEqual(d["disagreements"],[])
    def test_all_critical_pairs_match_preserved_key(self):
        d=verify()
        for g in d["critical_contrasts"].values():
            for r in g.values():self.assertEqual(r["matches"],r["planned"]);self.assertEqual(r["qualified"],r["planned"])
        q={(r["provider"],r["case"],r["slot"]):r["observation"] for r in d["rows"]}
        for p in PROVIDERS:
            for case,slot,c,t in (("d2",1,"M","NA"),("d2",2,"P","C"),("d3",2,"M","NA"),("d4",1,"M","NA"),("e2",1,"P","U"),("e2",2,"P","C")):
                o=q[p,case,slot];self.assertEqual((o["coverage"],o["truth"]),(c,t))
