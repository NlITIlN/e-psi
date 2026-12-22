import unittest
from b_new_structure_dispatch_dev07 import load
from b_new_structure_receipt_dev07 import scoring_row,summarize,PLAN_PIN,ORACLE_PIN
from b_runner_dev01 import B_ARMS,sha,canonical

class NewStructureReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.keys,_=load()
    def test_pins(self):
        self.assertEqual(sha(canonical(self.plan)),PLAN_PIN)
        self.assertEqual(sha(canonical(self.keys)),ORACLE_PIN)
    def row(self,text,status="ok"):
        r,k=self.plan[0],self.keys[0]
        return scoring_row(r,k,None if status=="missing" else dict(status=status,text=text))
    def test_matrix(self):
        self.assertTrue(self.row("Probability: 0.50")["logit_eligible"])
        self.assertTrue(self.row("Probability: 0.00")["grid_valid"])
        self.assertFalse(self.row("Probability: 0.00")["logit_eligible"])
        self.assertFalse(self.row("Probability: 0.53")["grid_valid"])
        self.assertTrue(self.row("Probability: 0.53")["parsed"])
        self.assertEqual(self.row("Probability: 0.53")["reason"],"off_grid")
        self.assertEqual(self.row("0.50")["reason"],"invalid_format")
        self.assertEqual(self.row("Probability: 0.50","technical_error")["reason"],"technical_error")
        self.assertEqual(self.row(None,"missing")["reason"],"not_observed")
    def test_oracle_injection(self):
        from fractions import Fraction as F
        rows=[scoring_row(r,k,dict(status="ok",text=f"Probability: {float(F(k['grid'])):.2f}")) for r,k in zip(self.plan,self.keys)]
        blocks=summarize(rows)
        self.assertEqual(len(blocks),4)
        self.assertTrue(all(b["combined_control_and_gT"] for b in blocks))
        self.assertTrue(all(b["counts"]["oracle_match"]==9 for b in blocks))
        self.assertTrue(all(b["joint_feasibility"]["prior"]["pair_exact_joint"] and b["joint_feasibility"]["control"]["joint_control_relative"] for b in blocks))
        self.assertTrue(all(len(b["contrasts"])==22 for b in blocks))
    def test_bad_control_does_not_erase_g(self):
        from fractions import Fraction as F
        rows=[scoring_row(r,k,dict(status="ok",text=f"Probability: {float(F(k['grid'])):.2f}")) for r,k in zip(self.plan,self.keys)]
        idx=next(i for i,r in enumerate(self.plan) if r["arm"]=="C1")
        rows[idx]=scoring_row(self.plan[idx],self.keys[idx],dict(status="ok",text="Probability: 0.00"))
        blocks=summarize(rows)
        b=next(b for b in blocks if b["model"]==rows[idx]["model"] and b["root"]==rows[idx]["root"])
        self.assertTrue(b["contrasts"]["g:T"]["exact_contains_target"])
        self.assertFalse(b["combined_control_and_gT"])
        self.assertNotIn("bC:T",b["contrasts"])
    def test_missing_arm_not_dropped_from_denominator(self):
        rows=[scoring_row(r,k,None) for r,k in zip(self.plan,self.keys)]
        blocks=summarize(rows)
        self.assertTrue(all(b["counts"]["planned"]==9 and b["counts"]["observed"]==0 for b in blocks))
        self.assertTrue(all(not b["contrasts"] for b in blocks))

if __name__=="__main__":unittest.main()
