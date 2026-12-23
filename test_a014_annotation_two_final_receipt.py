import unittest
from a014_annotation_two_final_receipt import build,PATH
from b_runner_dev01 import strict_json
class A014TwoFinalReceipt(unittest.TestCase):
    def test_exact_checkpoint(self):
        d=build(); self.assertEqual(strict_json(PATH.read_bytes()),d)
        s=d['packet_summary']
        self.assertEqual((s['planned_slots'],s['recognized_slots'],s['packet_gated_slots']),(108,72,72))
        self.assertEqual((s['final_packets'],s['contract_complete']),(2,2))
        self.assertIsNone(d['full_response_contract']['studio'])
        self.assertEqual(d['packet_state']['studio'],'unobserved')
        self.assertIsNone(s['scientific_score'])
    def test_labels_and_witness_are_separate(self):
        d=build()
        q,ds=[d['per_provider'][p] for p in ('qwen','deepseek')]
        self.assertEqual((q['narrow_anchor_match'],ds['narrow_anchor_match']),(32,32))
        self.assertEqual((q['quote_exact_unique'],ds['quote_exact_unique']),(32,31))
        self.assertEqual((q['F_with_missing_witness'],ds['F_with_missing_witness']),(1,0))
        pair=d['paired']['qwen:deepseek']; self.assertEqual((pair['comparable'],pair['paired_label_agree']),(36,35))
        disagreements=[g for g in d['disagreements'] if g['observations']['qwen']!=g['observations']['deepseek']]
        self.assertEqual([(g['model'],g['label'],g['slot']) for g in disagreements],[('1.7b','price_gaps',3)])
        self.assertFalse(d['scientific_acceptance'])