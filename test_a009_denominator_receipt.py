import unittest
from a009_denominator_receipt import verify
class A009ReceiptTests(unittest.TestCase):
    def test_receipt(self):
        d=verify()
        self.assertEqual(d["counts"],dict(planned=48,observed=48,qualified=48,joint_key_agrees=48,coverage_truth_key_agrees=48,fidelity_key_agrees=48))
        self.assertEqual(d["unanimous_slots"],16)
        self.assertEqual(d["disagreement_slots"],[])
        self.assertFalse(d["scientific_acceptance"])
        self.assertFalse(d["independence_claimed"])
    def test_separate_dimensions(self):
        d=verify()
        self.assertEqual(d["false_answer_faithful"],["b2","b8","n2","n4","n7"])
        for c in d["per_provider"].values():
            self.assertEqual({k:v for k,v in c.items() if k.startswith(("coverage_","truth_","fidelity_"))},dict(coverage_P=14,coverage_M=2,truth_S=7,truth_C=5,truth_U=2,truth_NA=2,fidelity_F=11,fidelity_I=2,fidelity_D=1,fidelity_NA=2))
if __name__=="__main__":unittest.main()
