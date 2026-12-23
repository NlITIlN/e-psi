import unittest,json
from pathlib import Path
from hashlib import sha256
from reviewer_dev32 import checks
class Dev32Receipt(unittest.TestCase):
    def test_receipt_rebuild(self):
        base=Path(__file__).parent
        r=base/'evidence/v36_dev27_review_checks_dev32_2026-12-23.json'
        e=base/'evidence/v36_dev27_selected_excerpts_2026-12-23.json'
        if not r.exists():
            r=base/r.name;e=base.parent/'dev27-review/dev27-selected-excerpts.json'
        d=json.loads(e.read_bytes());receipt=json.loads(r.read_bytes())
        self.assertEqual(sha256(e.read_bytes()).hexdigest(),receipt["selected_review_excerpt_sha256"])
        self.assertEqual(len(d["excerpts"]),receipt["selected_excerpt_count"])
        self.assertEqual(receipt["checks"],checks())
        self.assertFalse(d["full_raw_transfer"])
        self.assertFalse(receipt["scientific_acceptance"])
        for x in d["excerpts"]:
            self.assertEqual(sha256(x["t"].encode()).hexdigest(),x["sha256"])
            z=0
            for c in x["t"]:z=(z*31+ord(c))&0xffffffff
            self.assertEqual(z,x["browser_slice_rolling32"])
