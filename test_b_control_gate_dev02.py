import unittest
from b_control_gate_dev02 import *
class GateTests(unittest.TestCase):
    def all(self,v):return dict.fromkeys(CONTROL,v)
    def test_lower_boundary(self):
        r=assess("0.02",self.all("0"))
        self.assertTrue(r["control_probability_all_compatible"]);self.assertFalse(r["control_logit_gate_pass"]);self.assertIsNone(r["max_abs_logit_dC"])
        self.assertEqual(r["n_logit_eligible"],0)
    def test_upper_boundary(self):
        r=assess("0.98",self.all("1"));self.assertTrue(r["control_probability_all_compatible"]);self.assertFalse(r["control_logit_gate_pass"])
    def test_every_arm(self):
        self.assertFalse(assess("0.5",dict(zip(CONTROL,("0.80","0.55","0.15"))))["control_logit_gate_pass"])
        self.assertTrue(assess("0.5",self.all("0.5"))["control_logit_gate_pass"])
    def test_tie_even(self):
        self.assertTrue(assess("0.075",self.all("0.10"))["control_logit_gate_pass"])
        self.assertFalse(assess("0.075",self.all("0.05"))["control_logit_gate_pass"])
    def test_missing_offgrid(self):
        r=assess("0.5",{"C1":"0.5","C2":"0.51"});self.assertFalse(r["control_logit_gate_pass"]);self.assertIsNone(r["details"]["C2"]["probability_compatible"]);self.assertEqual(r["details"]["C3"]["reason"],"not_observed")
    def test_old_receipt_unchanged(self):
        from b_runner_dev01 import BASE,strict_json, prior
        d=strict_json((BASE/"evidence/v36_b_runner_replay_dev01_2026-12-23.json").read_bytes())["score"]
        for b in d["blocks"]:
            v={r["arm"]:r["value"] for r in d["ledger"] if (r["model"],r["block"])==(b["model"],b["block"]) and r["arm"] in CONTROL}
            q=assess(prior(b["block"]),v)
            self.assertEqual(q["control_probability_all_compatible"],b["control_all_compatible"])
            self.assertEqual(q["control_logit_gate_pass"],b["control_all_compatible"])

