import unittest
from dev40_peer_covariance_receipt import build,PATH
from b_runner_dev01 import strict_json
class PeerCovarianceReceipt(unittest.TestCase):
    def test_exact_receipt(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual(d['exact_excerpt_count'],10)
        self.assertFalse(d['complete_raw_archived'])
        self.assertEqual(d['provider_status'],dict(qwen='observed_final',deepseek='observed_final',studio='observed_final'))
        self.assertFalse(d['scientific_acceptance'])