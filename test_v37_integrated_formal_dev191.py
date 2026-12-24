"""Receipt integrity, exact name coverage and historical source preservation."""
import base64
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
REC = ROOT / "evidence/v37_dev191_integrated_formal_receipt.json"
STD = {"propext", "Classical.choice", "Quot.sound"}


def unpack(record):
    blob = base64.b64decode(record["base64"], validate=True)
    if len(blob) != record["bytes"] or hashlib.sha256(blob).hexdigest() != record["sha256"]:
        raise ValueError("blob integrity mismatch")
    return blob


def axioms(log, prefix):
    pattern = rf"^{prefix}'([^']+)' (depends on axioms: \[[^]]*\]|does not depend on any axioms)"
    pairs = re.findall(pattern, log, re.M)
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("duplicate theorem")
        names = set(re.findall(r"\[(.*?)\]", value)[0].split(", ")) if "[" in value else set()
        if not names <= STD:
            raise ValueError("non-standard axiom")
        result[name] = sorted(names)
    return result


class TestV37FormalIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(REC.read_text(encoding="utf-8"))
        cls.runs = {r["id"]: r for r in cls.r["runs"]}

    def test_exact_receipts(self):
        self.assertEqual(len(self.runs), 5)
        for entry in self.runs.values():
            env = {k: unpack(v) for k, v in entry["blobs"].items()}
            meta = json.loads(env["done.json"])
            self.assertEqual(meta, entry["metadata"])
            self.assertEqual(meta["exit"], entry["expected_exit"])
            for ext in ("stdout", "stderr"):
                self.assertEqual(meta[ext + "_sha256"], hashlib.sha256(env[ext]).hexdigest())
        tamper = dict(next(iter(self.runs.values()))["blobs"]["stdout"])
        tamper["bytes"] += 1
        with self.assertRaises(ValueError):
            unpack(tamper)

    def test_manifest(self):
        paths = set()
        for row in self.r["source_manifest"]:
            p = ROOT / row["path"]
            self.assertTrue(p.resolve().is_relative_to(ROOT))
            self.assertNotIn(row["path"], paths)
            paths.add(row["path"])
            b = p.read_bytes()
            self.assertEqual((len(b), hashlib.sha256(b).hexdigest()), (row["bytes"], row["sha256"]))
        self.assertEqual(len(paths), 40)
        history = json.loads((ROOT / "evidence/v36_dev93_consolidated_formal_ledger.json").read_text(encoding="utf-8"))
        for row in history["rows"]:
            self.assertEqual(hashlib.sha256((ROOT / row["lean_file"]).read_bytes()).hexdigest(), row["lean_sha256"])

    def test_actual_names_and_axioms(self):
        core = axioms(unpack(self.runs["dev191-core-audit"]["blobs"]["stdout"]).decode(), "")
        real = axioms(unpack(self.runs["dev191-integrated-real"]["blobs"]["stdout"]).decode(), r"info: EPsiV37Audit\.lean:\d+:\d+: ")
        self.assertEqual(core, self.r["core_theorems"])
        self.assertEqual(real, self.r["real_theorems"])
        self.assertEqual((len(core), len(real), len(core.keys() | real.keys())), (203, 274, 477))
        for path, seen in [("formal/Dev191CoreAudit.lean", core), ("formal_real/EPsiV37Audit.lean", real)]:
            self.assertEqual(set(re.findall(r"^#print axioms ([\w.]+)", (ROOT / path).read_text(encoding="utf-8"), re.M)), set(seen))
        with self.assertRaises(ValueError):
            axioms("'x' depends on axioms: [sorryAx]\n", "")
        with self.assertRaises(ValueError):
            axioms("'x' does not depend on any axioms\n'x' does not depend on any axioms\n", "")

    def test_refinement_import_is_exact(self):
        orig = (ROOT / "formal_real/EPsiEvidenceRefinement.lean").read_text(encoding="utf-8-sig")
        src = (ROOT / "formal_real/EPsiSourceSemantics.lean").read_text(encoding="utf-8-sig")
        marker = "end EPsiSourceSemantics"
        self.assertEqual(src.strip(), orig[:orig.index(marker) + len(marker)].strip())
        suffix = orig.split("namespace EPsiEvidenceRefinement", 1)[1]
        new = (ROOT / "formal_real/EPsiEvidenceRefinementIntegrated.lean").read_text(encoding="utf-8")
        self.assertEqual(new, "import EPsiSourceSemantics\n\nnamespace EPsiEvidenceRefinement" + suffix)
        imports = (ROOT / "formal_real/EPsiV37Audit.lean").read_text(encoding="utf-8")
        self.assertNotIn("import EPsiEvidenceRefinement\n", imports)
        self.assertIn("import EPsiEvidenceRefinementIntegrated\n", imports)

    def test_controls(self):
        text = lambda name: unpack(self.runs[name]["blobs"]["stdout"]).decode()
        self.assertIn("Build completed successfully (4481 jobs)", text("dev191-integrated-real"))
        self.assertIn("Build completed successfully", text("dev191-core-build"))
        self.assertIn("is false", text("dev191-core-negative"))
        self.assertIn("unsolved goals", text("dev191-real-negative"))
        self.assertEqual([self.runs[k]["metadata"]["exit"] for k in ("dev191-core-negative", "dev191-real-negative")], [1, 1])


if __name__ == "__main__":
    unittest.main()
