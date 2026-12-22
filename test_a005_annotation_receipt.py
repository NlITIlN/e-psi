import json
import unittest
from pathlib import Path

ROOT = Path(__file__).parent

def compare(fixture, receipt):
    by_case = {row["id"]: row for row in fixture["cases"]}
    if set(receipt["providers"]) != set(fixture["dispatch_manifest"]):
        raise ValueError("provider mismatch")
    results = {}
    for provider, manifest in fixture["dispatch_manifest"].items():
        lookup = {row["blind_id"]: row["case_id"] for row in manifest}
        rows = receipt["providers"][provider]["rows"]
        if len(rows) != len(lookup) or {r["blind_id"] for r in rows} != set(lookup):
            raise ValueError("missing, extra or duplicate blind row")
        counts = dict(key=0, coverage=0, qualifier=0)
        span_errors = []
        for row in rows:
            case = by_case[lookup[row["blind_id"]]]
            if case["id"] != row["case_id"]:
                raise ValueError("mapping mismatch")
            coverage = row["coverage"]
            if set(coverage) != set(case["author_coverage"]) or set(coverage) != set(row["slot_spans"]):
                raise ValueError("slot set mismatch")
            if set(coverage.values()) - {"present", "missing"}:
                raise ValueError("invalid slot state")
            x,o,u = row["key"]
            if x not in "01N" or o not in "01" or u not in "SU":
                raise ValueError("invalid code")
            if (o=="1") != ("missing" in coverage.values()) or (x=="N" and u!="U") or (x=="0" and u!="S"):
                raise ValueError("internal inconsistency")
            if row["qualifier"] not in {"preserved","omitted","contradicted","not_applicable"}:
                raise ValueError("invalid qualifier")
            counts["key"] += row["key"] == case["author_key"]
            counts["coverage"] += coverage == case["author_coverage"]
            counts["qualifier"] += row["qualifier"] == case["author_qualifier"]
            for slot,span in row["slot_spans"].items():
                if bool(span)!=(coverage[slot]=="present") or (span and span not in case["answer"]):
                    span_errors.append([provider,row["blind_id"],slot,span])
        results[provider]=(counts,span_errors)
    return results

class TestA005Receipt(unittest.TestCase):
    def setUp(self):
        self.fixture=json.loads((ROOT/"fixtures/task_a_source_backed_a005.json").read_text(encoding="utf-8"))
        self.receipt=json.loads((ROOT/"evidence/v36_a005_machine_annotation_2026-12-22.json").read_text(encoding="utf-8"))
    def test_blind_id_slot_and_qualifier_counts(self):
        r=compare(self.fixture,self.receipt)
        self.assertEqual(r["qwen"][0],dict(key=19,coverage=19,qualifier=18))
        self.assertEqual(r["deepseek"][0],dict(key=19,coverage=19,qualifier=19))
        self.assertEqual(r["gemini_studio"][0],dict(key=19,coverage=19,qualifier=19))
    def test_span_failure_preserved_not_corrected(self):
        r=compare(self.fixture,self.receipt)
        self.assertEqual(r["deepseek"][1],[["deepseek","D96WI","rate_change_pp","10.3 percentage points higher than March"]])
        self.assertEqual(r["qwen"][1],[])
        self.assertEqual(r["gemini_studio"][1],[])
    def test_missing_blind_id_rejected(self):
        self.receipt["providers"]["qwen"]["rows"].pop()
        with self.assertRaises(ValueError):
            compare(self.fixture,self.receipt)
    def test_wrong_slot_invalid(self):
        self.receipt["providers"]["qwen"]["rows"][0]["coverage"]["extra"]="present"
        with self.assertRaises(ValueError):
            compare(self.fixture,self.receipt)

