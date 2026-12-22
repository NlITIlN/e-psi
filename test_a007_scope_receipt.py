import unittest
from a007_scope_receipt import verify,build
class A007ReceiptTests(unittest.TestCase):
    def test_observed_receipt(self):
        d=verify()
        self.assertEqual(d["counts"],dict(planned=48,observed=48,qualified=48,key_agrees=48,cue_evaluable=45,cue_all_present=45))
        self.assertEqual(d["unanimous_slots"],16)
        self.assertEqual(d["disagreement_slots"],[])
        self.assertFalse(d["scientific_acceptance"])
        self.assertFalse(d["new_independent_real_units"])
    def test_counts_by_provider(self):
        d=build()
        for c in d["per_provider"].values():
            self.assertEqual((c["coverage_P"],c["coverage_M"],c["truth_S"],c["truth_C"],c["truth_U"],c["truth_NA"]),(15,1,9,3,3,1))
if __name__=="__main__":unittest.main()
