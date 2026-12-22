import unittest
from a010_annotation_receipt import verify
class A010ActualAnnotationTests(unittest.TestCase):
    def test_initial_and_fallback_unchanged(self):
        d=verify()
        self.assertEqual((d["initial_wave"]["planned"],d["initial_wave"]["qualified"],d["initial_wave"]["studio_observed"]),(96,64,0))
        self.assertTrue(d["initial_wave"]["initial_missing_preserved"])
        self.assertEqual((d["fallback_wave"]["planned"],d["fallback_wave"]["qualified"]),(32,32))
        self.assertFalse(d["fallback_wave"]["initial_overwritten"])
        self.assertEqual(d["attempted_slots_including_failed_initial_studio"],128)
    def test_combined_distinct_slots(self):
        d=verify()
        self.assertEqual((d["aggregate_distinct_provider_slots"],d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"]),(96,32,32,32))
        self.assertEqual(d["disagreements"],[])
        self.assertFalse(d["scientific_acceptance"])
        for c in d["per_provider"].values():
            self.assertEqual((c["qualified"],c["coverage_P"],c["coverage_M"],c["truth_S"],c["truth_C"],c["quote_exact_unique"],c["numeric_matches"]),(32,24,8,19,5,24,10))
if __name__=="__main__":unittest.main()
