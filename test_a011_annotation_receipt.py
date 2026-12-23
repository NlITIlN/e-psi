import unittest
from a011_annotation_receipt import verify
class A011CompleteWave(unittest.TestCase):
    def test_denominators(self):
        d=verify()
        self.assertEqual((d["initial_wave"]["observed"],d["initial_wave"]["qualified"]),(64,63))
        self.assertEqual((d["fallback_wave"]["observed"],d["fallback_wave"]["qualified"]),(32,32))
        self.assertEqual((d["planned_distinct_provider_slots"],d["planned_attempt_slots_including_failed_first_studio"]),(96,128))
        self.assertEqual((d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"]),(31,25,21))
        self.assertEqual(sum(r["qualified"] for r in d["rows"]),95)
        self.assertTrue(d["first_wave_unmodified"])
        self.assertFalse(d["fallback_wave"]["original_failure_overwritten"])
        self.assertFalse(d["scientific_acceptance"])
    def test_pairwise_and_anchors(self):
        d=verify()
        p=d["per_provider"]
        self.assertEqual([p[x]["narrow_anchor_match"] for x in ("qwen","deepseek","studio")],[10,13,13])
        self.assertEqual([p[x]["quote_exact_unique"] for x in ("qwen","deepseek","studio")],[28,29,31])
        self.assertEqual(d["paired"]["qwen:deepseek"]["paired_label_agree"],25)
        self.assertEqual(d["paired"]["qwen:studio"]["paired_label_agree"],28)
        self.assertEqual(d["paired"]["deepseek:studio"]["paired_label_agree"],29)
        self.assertEqual(len(d["disagreements"]),11)
        self.assertFalse(d["quote_witness_is_semantic_validation"])
