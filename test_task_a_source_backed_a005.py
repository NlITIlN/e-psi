"""Structural candidate and per-slot aggregation contract, not semantic gold."""
import json
from pathlib import Path
import unittest

P=Path(__file__).parent/"fixtures"/"task_a_source_backed_a005.json"
class A005CandidateTests(unittest.TestCase):
    def setUp(self):
        self.f=json.loads(P.read_bytes())
        self.rows=self.f["cases"]
        self.families={r["letter"]:r for r in self.f["families"]}
    def test_candidate_scope(self):
        self.assertEqual(self.f["scope"],"candidate_intake_not_admitted")
        self.assertIs(self.f["human_ground_truth"],False)
        self.assertIs(self.f["independence_claimed"],False)
        self.assertIs(self.f["acceptance_claimed"],False)
    def test_four_roots_nineteen_rows(self):
        self.assertEqual(len(self.families),4)
        self.assertEqual(len({f["root"] for f in self.families.values()}),4)
        self.assertEqual(len({f["source"] for f in self.families.values()}),4)
        self.assertEqual(len(self.rows),19)
        self.assertEqual(len({r["id"] for r in self.rows}),19)
        for letter in self.families:
            rows=[r for r in self.rows if r["family"]==letter]
            self.assertEqual({r["author_key"][:2] for r in rows if r["author_key"][0]!="N"},{"00","01","10","11"})
    def test_slot_coverage_is_separate_from_truth_and_qualifier(self):
        for r in self.rows:
            cov=r["author_coverage"]
            self.assertEqual(set(cov),set(self.families[r["family"]]["slots"]))
            self.assertLessEqual(set(cov.values()),{"present","missing"})
            self.assertEqual(r["author_key"][1],"1" if "missing" in cov.values() else "0")
        self.assertTrue(any(r["author_key"]=="10S" and r["author_qualifier"]=="contradicted" for r in self.rows))
    def test_contrasting_literal_claim(self):
        rows=[r for r in self.rows if r["family"]=="I" and "household surveys" in r["answer"]]
        self.assertEqual(len(rows),2)
        self.assertEqual({r["author_key"] for r in rows},{"N0U","10S"})
        self.assertEqual(rows[0]["author_coverage"],rows[1]["author_coverage"])
    def test_blind_orders_unique(self):
        ids={r["id"] for r in self.rows}
        blinds=[]
        for d in self.f["dispatch_manifest"].values():
            self.assertEqual(len(d),19)
            self.assertEqual({r["case_id"] for r in d},ids)
            blinds.extend(r["blind_id"] for r in d)
        self.assertEqual(len(set(blinds)),57)


    def test_blind_export_excludes_key(self):
        from tools.export_a005_blind import load_fixture, export_blind
        f=load_fixture()
        for provider, dispatch in f["dispatch_manifest"].items():
            prompt=export_blind(f,provider)
            self.assertNotIn("https://",prompt)
            for fam in f["families"]:
                self.assertIn("Required slots: "+", ".join(fam["slots"]),prompt)
            for row in f["cases"]:
                self.assertNotIn(row["id"],prompt)
                self.assertNotIn(row["reason"],prompt)
                self.assertIn(row["answer"],prompt)
            for m in dispatch:
                self.assertEqual(prompt.count(m["blind_id"]+" ["),1)
            for other in set(f["dispatch_manifest"])-{provider}:
                for m in f["dispatch_manifest"][other]:
                    self.assertNotIn(m["blind_id"]+" [",prompt)
