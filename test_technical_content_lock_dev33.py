import unittest
from technical_content_lock_dev33 import build,PATH,scientific_guard
from b_runner_dev01 import strict_json
class ContentLockDev33(unittest.TestCase):
    def test_exact_snapshot(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual((d["artifact_count"],d["historical_unchanged"],d["new_artifacts"]),(642,387,255))
        self.assertFalse(d["scientific_partition_frozen"]);self.assertTrue(d["pending_a014_blind_votes"])
    def test_no_scientific_gate_from_technical_lock(self):
        with self.assertRaises(ValueError):scientific_guard(build())
