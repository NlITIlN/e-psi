import hashlib
import json
from collections import Counter
from pathlib import Path
import unittest

from a_pilot_reference import CLASSES

ARTIFACT = Path(__file__).parent / "fixtures" / "task_a_train_s0.json"
DIGEST = "4cc6ef1638b4a03344f249eaed5e206b1ad361223be409b2bef6b0e1851b5974"


class TaskATrainS0(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(ARTIFACT.read_text(encoding="utf-8"))

    def test_locked_bytes_and_scope(self):
        self.assertEqual(hashlib.sha256(ARTIFACT.read_bytes()).hexdigest(), DIGEST)
        self.assertEqual((self.payload["scope"], self.payload["split"]), ("synthetic_fixture", "train"))

    def test_balanced_realized_coverage_and_exact_fixture_oracle(self):
        counts, ids = Counter(), set()
        for row in self.payload["rows"]:
            self.assertNotIn(row["case_id"], ids)
            ids.add(row["case_id"])
            evidence = set(row["dossier"])
            self.assertIn(row["required"], evidence)
            statements = {slot.strip() + "." for slot in row["text"].rstrip(".").split(".")}
            unsupported = any(s not in evidence for s in statements)
            omitted = row["required"] not in statements
            actual = f"A{int(unsupported)}{int(omitted)}"
            self.assertEqual(actual, row["expected"])
            counts[row["root"], actual] += 1
        self.assertEqual(len(ids), 16)
        self.assertEqual(len({name for name, _ in counts}), 4)
        self.assertEqual(set(code for _, code in counts), set(CLASSES))
        self.assertEqual(set(counts.values()), {1})
