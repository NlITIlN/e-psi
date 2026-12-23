import unittest
from a014_annotation_final_receipt import build,PATH
from b_runner_dev01 import strict_json
class A014FinalReceipt(unittest.TestCase):
    def test_exact_checkpoint(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        s=d['packet_summary']
        self.assertEqual((s['planned_slots'],s['recognized_slots'],s['packet_gated_slots']),(108,108,108))
        self.assertEqual((s['final_packets'],s['contract_complete']),(3,3))
        self.assertIsNone(s['scientific_score'])
    def test_preserve_disagreements_and_anchors(self):
        d=build()
        self.assertEqual((d['fully_qualified_slots'],d['unanimous_coverage_truth']),(36,33))
        self.assertEqual([x['narrow_anchor_match'] for x in d['per_provider'].values()],[32]*3)
        self.assertEqual([x['paired_label_agree'] for x in d['paired'].values()],[35,33,34])
        self.assertEqual([(x['model'],x['label'],x['slot']) for x in d['disagreements']],
                         [('1.7b','period',3),('1.7b','price_gaps',3),('1.7b','output_scope',3)])
        self.assertEqual(d['per_provider']['qwen']['F_with_missing_witness'],1)
        self.assertEqual(d['per_provider']['studio']['F_with_missing_witness'],0)
        self.assertFalse(d['scientific_acceptance'])