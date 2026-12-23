import unittest
import technical_checkpoint_dev54 as r
from b_runner_dev01 import strict_json
class CheckpointTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=r.build()
    def test_receipt(self):self.assertEqual(self.d,strict_json(r.PATH.read_bytes()))
    def test_preservation(self):
        self.assertEqual(self.d['artifact_count'],915);self.assertEqual(self.d['unchanged_previous'],677)
        self.assertEqual(sum(x['unchanged_from_dev38'] for x in self.d['artifacts']),677)
    def test_readiness(self):
        self.assertFalse(self.d['readiness']['methodological_readiness_candidate'])
        self.assertIn('source_rights_reviewed',self.d['readiness']['failed'])
        self.assertIn('runner_reproducible',self.d['readiness']['unverified'])
        self.assertFalse(self.d['scientific_partition_frozen'])
    def test_b50_is_subset(self):
        self.assertEqual(self.d['B50']['raw_byte_equal'],120)
        self.assertIsNone(self.d['actual_readiness_evidence']['runner_reproducible'])
if __name__=='__main__':unittest.main()
