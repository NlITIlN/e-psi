import unittest
from prospective_dev22_24_receipt import build,PATH
from b_runner_dev01 import strict_json
class ProspectiveReceipt(unittest.TestCase):
    def test_receipt_rebuild_and_scope(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d);self.assertEqual(d['historical_ids_unmapped'],12);self.assertFalse(d['qwen']['full_raw_transfer']);self.assertFalse(d['scientific_acceptance']);self.assertFalse(d['model_training'])
