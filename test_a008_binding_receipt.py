import unittest
from a008_binding_receipt import verify
class A008ReceiptTests(unittest.TestCase):
    def test_receipt(self):
        d=verify()
        self.assertEqual(d["counts"],dict(planned=42,observed=42,qualified=42,joint_key_agrees=42,coverage_truth_key_agrees=42,fidelity_key_agrees=42))
        self.assertEqual(d["unanimous_slots"],14)
        self.assertFalse(d["scientific_acceptance"])
        self.assertEqual(d["disagreement_slots"],[])
    def test_non_equivalence(self):
        d=verify()
        self.assertEqual(d["literal_pass_not_faithful"],["f3","f7","g5"])
        self.assertEqual(d["false_answer_faithful"],["f2","f4","g2"])
        self.assertEqual(sum(v is True for v in d["fixture_cues"].values()),10)
if __name__=="__main__":unittest.main()
