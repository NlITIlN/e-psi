from copy import deepcopy
import json
from pathlib import Path
import unittest
from a004_annotation_reference import compare
R=Path(__file__).parent
class A004ReceiptChecks(unittest.TestCase):
    def setUp(self):
        self.f=json.loads((R/"fixtures"/"task_a_source_backed_a004.json").read_bytes())
        self.raw=json.loads((R/"evidence"/"v36_a004_machine_annotation_2026-12-22.json").read_bytes())
    def test_exact_observed_comparison(self):
        for v in compare(self.f,self.raw).values():
            self.assertEqual(v["observed"],22)
            self.assertEqual(v["matched_author_key"],22)
    def test_missing_extra_duplicate_rejected(self):
        for variant in ("missing","extra","duplicate"):
            a=deepcopy(self.raw)
            rows=a["providers"]["qwen"]["verdicts"]
            if variant=="missing": rows.pop()
            elif variant=="extra": rows[0]["blind_id"]="UNKNOWN"
            else: rows[1]["blind_id"]=rows[0]["blind_id"]
            with self.assertRaises(ValueError): compare(self.f,a)
    def test_valid_disagreement_retained(self):
        a=deepcopy(self.raw)
        row=a["providers"]["qwen"]["verdicts"][0]
        row["o"]="0" if row["o"]=="1" else "1"
        q=compare(self.f,a)["qwen"]
        self.assertEqual(q["matched_author_key"],21)
        self.assertEqual(len(q["mismatches"]),1)
    def test_ambiguous_x_is_not_zero(self):
        a=deepcopy(self.raw)
        row=next(r for r in a["providers"]["qwen"]["verdicts"] if r["x"]=="N")
        row["x"]="0"
        with self.assertRaises(ValueError): compare(self.f,a)
