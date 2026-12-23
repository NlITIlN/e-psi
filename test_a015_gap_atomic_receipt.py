import unittest
from a015_gap_atomic_receipt import build,PATH
from b_runner_dev01 import strict_json
class A015Receipt(unittest.TestCase):
    def test_exact_receipt(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        s=d['packet_summary']
        self.assertEqual((s['planned_slots'],s['recognized_slots'],s['packet_gated_slots']),(96,64,64))
        self.assertEqual((s['final_packets'],s['contract_complete']),(2,2))
        self.assertIsNone(s['scientific_score'])
    def test_five_disagreements_not_gold(self):
        d=build()
        self.assertEqual(d['paired']['qwen:deepseek'],{'comparable':32,'coverage_truth_agree':27})
        self.assertEqual(d['per_provider']['deepseek']['author_match'],32)
        self.assertEqual(d['per_provider']['qwen']['author_match'],27)
        self.assertEqual({(r['case'],r['slot']) for r in d['rows'] if r['author_match'] is False},
                         {('r3',3),('r3',4),('r4',3),('e3',3),('r5',4)})
        self.assertEqual(d['fully_qualified'],0)
        self.assertTrue(d['fidelity_enum_defined_in_packet_but_semantics_underspecified'])
        self.assertFalse(d['scientific_acceptance'])