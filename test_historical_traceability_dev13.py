import unittest
from pathlib import Path
from b_runner_dev01 import sha,strict_json
from historical_traceability_dev13 import build
class HistoricalTraceabilityTests(unittest.TestCase):
    def test_pinned_ledger_and_unmapped_ids(self):
        raw=(Path(__file__).parent/"evidence/v36_historical_traceability_dev13_2026-12-23.json").read_bytes()
        self.assertEqual(sha(raw),"2cbdc6e9a865568475d101b1be9b12b0bd1c9fefb6df309620b766aca0d3beb2")
        d=build();self.assertEqual(d,strict_json(raw))
        self.assertEqual(len(d["base_ids"]),22)
        self.assertEqual(len(d["unmapped_base_ids"]),12)
        self.assertIn("T10",d["unmapped_base_ids"]);self.assertIn("T10b",d["supplementary"])
        self.assertFalse(d["historical_T01_T22_recovered"])
        self.assertEqual(len(d["actual_step3_self_test_ids"]),7)
    def test_exact_available_anchors(self):
        d=build()
        self.assertEqual(d["exact_t10b"],dict(ols="-1/5",residuals=[["0","0"],["0","0"]],R=[["0","0"],["0","0"]]))
        self.assertEqual(d["exact_t19"]["rounded"],["17/20","1/4"])
        self.assertEqual(d["exact_t20"],dict(rank=286,max_early_finite=14,first_blocked=15))
        self.assertEqual(d["exact_t22"],dict(main="161/200",did="1/20"))
if __name__=="__main__":unittest.main()