import unittest
from technical_checkpoint_dev38 import build,PATH
from b_runner_dev01 import strict_json
class TechnicalCheckpointDev38(unittest.TestCase):
    def test_exact_snapshot(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual((d['artifact_count'],d['unchanged_previous'],d['new_artifacts']),(677,642,35))
        self.assertEqual(d['suite_count'],578)
    def test_separate_actual_readiness(self):
        d=build();r=d['readiness']
        self.assertTrue(d['actual_readiness_evidence']['artifact_lock_verified'])
        self.assertFalse(r['technical_candidate_complete'])
        self.assertFalse(r['methodological_readiness_candidate'])
        self.assertIsNone(r['trace_route'])
        self.assertIn('historical_runner_passed',r['unverified'])
        self.assertIn('source_requirements_covered',r['failed'])
        self.assertFalse(r['holdout_access'])