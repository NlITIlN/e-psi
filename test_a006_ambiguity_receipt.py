import unittest
from a006_ambiguity_receipt import verify
class A006ReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=verify()
    def test_denominators(self):
        self.assertEqual(self.d["counts"],dict(planned=60,observed=60,qualified=60,key_agrees=58,coverage_unclear=0,claim_uncertain=4))
        self.assertEqual(self.d["coverage_unanimous_slots"],20)
        self.assertEqual(self.d["unanimous_slots"],19)
    def test_disagreement_preserved(self):
        self.assertEqual(self.d["disagreement_slots"],[dict(case="n5",slot=1,key=dict(coverage="P",truth="U"),labels={"qwen":dict(coverage="P",truth="C"),"deepseek":dict(coverage="P",truth="C"),"studio":dict(coverage="P",truth="U")})])
        self.assertFalse(self.d["scientific_acceptance"])
if __name__=="__main__":unittest.main()
