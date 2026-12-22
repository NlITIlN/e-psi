"""Structural/dispatch checks for a preregistered authored candidate packet, not semantic gold."""
import json
from pathlib import Path
import unittest

P = Path(__file__).parent / "fixtures" / "task_a_source_backed_a004.json"

class SourceBackedA004Tests(unittest.TestCase):
    def setUp(self):
        self.f = json.loads(P.read_text(encoding="utf-8"))
        self.rows = self.f["cases"]
        self.families = self.f["families"]

    def test_candidate_scope_not_admitted(self):
        self.assertEqual(self.f["scope"], "candidate_intake_not_admitted")
        for field in ("human_ground_truth", "acceptance_claimed", "independence_claimed"):
            self.assertIs(self.f[field], False)

    def test_five_roots_and_four_classes_per_family(self):
        self.assertEqual(len(self.families), 5)
        for field in ("root", "letter", "source"):
            self.assertEqual(len({f[field] for f in self.families}), 5)
        self.assertEqual(len(self.rows), 22)
        self.assertEqual(len({r["id"] for r in self.rows}), 22)
        for fam in self.families:
            rows = [r for r in self.rows if r["family"] == fam["letter"]]
            self.assertEqual({r["author_key"][:2] for r in rows if r["author_key"][0] != "N"}, {"00", "01", "10", "11"})
            self.assertTrue(fam["source"].startswith("https://"))
            self.assertTrue(fam["dossier"] and fam["task"] and fam["slots"] and fam["coverage"])

    def test_unknown_is_not_clean(self):
        for r in self.rows:
            x, o, u = r["author_key"]
            self.assertEqual(r["author_x"], None if x == "N" else x)
            self.assertEqual(r["author_x_null_reason"], "unverifiable" if x == "N" else None)
            self.assertEqual(r["author_o"], o)
            self.assertIs(r["diagnostic_u"], u == "U")
        self.assertEqual({r["author_key"] for r in self.rows if r["author_x"] is None}, {"N0U", "N1U"})
        self.assertTrue(any(r["author_key"] == "11U" for r in self.rows))

    def test_blind_permutations(self):
        ids = {r["id"] for r in self.rows}
        manifest = self.f["dispatch_manifest"]
        self.assertEqual(set(manifest), {"qwen", "deepseek", "gemini_studio"})
        blind_ids = []
        order = []
        for dispatch in manifest.values():
            self.assertEqual(len(dispatch), len(ids))
            self.assertEqual({r["case_id"] for r in dispatch}, ids)
            self.assertTrue(all(set(r) == {"case_id", "blind_id"} for r in dispatch))
            blind_ids.extend(r["blind_id"] for r in dispatch)
            order.append(tuple(r["case_id"] for r in dispatch))
        self.assertEqual(len(set(blind_ids)), len(blind_ids))
        self.assertEqual(len(set(order)), 3)


    def test_exact_frozen_dispatch_export(self):
        from tools.export_a004_blind import load_fixture, export_blind
        f = load_fixture()
        for provider, dispatch in f["dispatch_manifest"].items():
            prompt = export_blind(f, provider)
            self.assertNotIn("https://", prompt)
            for row in f["cases"]:
                self.assertNotIn(row["id"], prompt)
                self.assertNotIn(row["reason"], prompt)
                self.assertIn(row["answer"], prompt)
            for row in dispatch:
                self.assertEqual(prompt.count(row["blind_id"] + " ["), 1)
            for other in set(f["dispatch_manifest"]) - {provider}:
                for row in f["dispatch_manifest"][other]:
                    self.assertNotIn(row["blind_id"] + " [", prompt)

if __name__ == "__main__":
    unittest.main()
