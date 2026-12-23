import unittest
from a013_annotation_receipt import build,PATH
from b_runner_dev01 import strict_json
class A013AnnotationReceipt(unittest.TestCase):
    def test_exact_receipt(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual((d['planned'],d['strict_slot_qualified']),(108,73))
        self.assertEqual(d['fully_qualified_slots'],1)
        self.assertFalse(d['full_response_contract']['qwen'])
        self.assertEqual(d['paired']['deepseek:studio']['paired_label_agree'],36)
        self.assertEqual(d['per_provider']['deepseek']['narrow_anchor_match'],24)
        self.assertEqual(d['per_provider']['studio']['narrow_anchor_match'],24)
    def test_array_salvage_is_not_primary(self):
        d=build();q=d['qwen_array_diagnostic']
        self.assertEqual((q['rows'],q['counts']['qualified'],q['counts']['F_with_missing_witness']),(36,34,15))
        self.assertTrue(q['not_primary_score'])
        self.assertEqual(d['per_provider']['qwen']['qualified'],1)
        self.assertEqual(d['per_provider']['qwen']['narrow_anchor_qualified'],0)
        self.assertFalse(d['scientific_acceptance'])
