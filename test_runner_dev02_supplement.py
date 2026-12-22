import unittest, copy
from runner_dev02_supplement import *
from b_control_gate_dev02 import assess
class SupplementTests(unittest.TestCase):
    def test_denominators(self):
        r=build();d=r["B"]["denominators"]
        self.assertEqual((d["planned_blocks"],d["control_logit_pass"],d["T:g_residual:calculable"],d["T:b_prior_residual:calculable"],d["T:b_control_residual:calculable"],d["both_all_C_and_gT"]),(14,3,12,12,9,0))
        self.assertEqual((d["rC_point_identities"],d["b_point_identities"]),(64,31))
        self.assertEqual(d["probability_fields_with_value"],126)
    def test_offgrid_is_preserved(self):
        r=next(x for x in build()["B"]["blocks"] if (x["model"],x["block"])==("1.7b","seal_counts_v1"))
        self.assertEqual(r["probability_errors"]["C1"]["value"],"9/50")
        self.assertFalse(r["probability_errors"]["C1"]["grid_valid"])
        self.assertIsNone(r["dC"]);self.assertEqual(r["control"]["control_status"],"incomplete_control")
        self.assertIsNotNone(r["pairs"]["T"]["b_prior_residual"]);self.assertIsNone(r["pairs"]["T"]["b_control_residual"])
    def test_boundary_cells_exact_parity(self):
        for p,q in (("0.025","0.00"),("0.975","1.00")):
            r=assess(p,dict.fromkeys(CONTROL,q));self.assertTrue(r["control_probability_all_compatible"]);self.assertFalse(r["control_logit_gate_pass"])
        self.assertTrue(assess("0.125",dict.fromkeys(CONTROL,"0.10"))["control_logit_gate_pass"])
        self.assertFalse(assess("0.125",dict.fromkeys(CONTROL,"0.15"))["control_logit_gate_pass"])
    def test_c_events_not_triple_counted(self):
        r=build()["C"]["counts"]["c_live"];self.assertEqual((r["planned_slot_events"],r["planned_fields"],r["unique_bad_quote_events"],r["unclear_label_events"],r["unique_unqualified_events"],r["contract_valid_fields"]),(192,576,1,1,2,572))
        self.assertEqual(build()["C"]["counts"]["c_rubric"]["planned_slot_events"],36)
    def test_conflicting_shared_quote_rejected(self):
        d=load(AC_FILE);0
        row=next(x for x in d["result"]["ledger"] if x["batch"]=="c_live");row["quote_evidence"].append({"quote":"tampered"})
        with self.assertRaises(ValueError):c_events(d)
    def test_receipt_reproducibility(self):
        self.assertEqual(build(),load("evidence/v36_runner_dev02_supplement_2026-12-23.json"))

