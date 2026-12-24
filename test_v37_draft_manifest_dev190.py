"""Validate the frozen Dev190 draft document inventory and scope guards."""
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
REC = ROOT / "evidence/v37_draft_document_manifest_dev190.json"


class TestV37Draft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(REC.read_text(encoding="utf-8"))

    def test_exact_documents(self):
        seen = set()
        for entry in self.r["documents"]:
            p = ROOT / entry["path"]
            self.assertTrue(p.resolve().is_relative_to(ROOT / "docs"))
            self.assertNotIn(entry["path"], seen)
            seen.add(entry["path"])
            data = p.read_bytes()
            self.assertEqual(len(data), entry["bytes"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
        self.assertEqual(len(seen), 39)

    def test_crosslinks_and_rows(self):
        p = ROOT / "docs/E_Psi_Passport_v3_7_DRAFT_RU.md"
        l = ROOT / "docs/v37_draft_change_ledger.md"
        links = set()
        for f in (p, l):
            links.update(re.findall(r"\]\(([^)]+\.md)\)", f.read_text(encoding="utf-8")))
        self.assertTrue(all((p.parent / link).is_file() for link in links))
        ids = re.findall(r"^\| P0-R(\d{2})-", l.read_text(encoding="utf-8"), re.M)
        self.assertEqual(ids, [f"{i:02}" for i in range(1, 15)])
        self.assertEqual(ids, self.r["requirement_ids"])
        self.assertEqual({"docs/" + v for v in links} | {str(p.relative_to(ROOT)).replace("\\", "/"), str(l.relative_to(ROOT)).replace("\\", "/"), "docs/E_Psi_Passport_v3_6_RC1_RU.md", "docs/E_Psi_Spec_v3_6_RC1_RU.md"}, {e["path"] for e in self.r["documents"]})

    def test_original_spec_and_passport(self):
        for name, digest in [("E_Psi_Passport_v3_6_RC1_RU.md", "1e35d48450d15c4b059d2ed5e0d3c53bb880da33537168cb6134761d41507091"), ("E_Psi_Spec_v3_6_RC1_RU.md", "43dbf5a82fa17ef0dfe4ab111a9dc652fd906379a8ee129bc556a41797eeaf39")]:
            self.assertEqual(hashlib.sha256((ROOT / "docs" / name).read_bytes()).hexdigest(), digest)

    def test_scope_and_non_adoption(self):
        self.assertEqual(self.r["status"], "draft_not_adopted")
        self.assertEqual(self.r["scientific_admitted_n"], 0)
        self.assertEqual(self.r["scope"], "method-development/evaluation only")
        self.assertEqual(self.r["base_commit"], "c8bbf528503c109edc24bba2b9cc1312da1bda0f")


if __name__ == "__main__":
    unittest.main()
