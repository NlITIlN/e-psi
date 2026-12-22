import json,unittest
from pathlib import Path
from a_candidate_registry import registry
class TestACandidateRegistry(unittest.TestCase):
    def test_exact_frozen_registry(self):
        d=registry();self.assertEqual(d,json.loads(Path('evidence/v36_a_candidate_registry_2026-12-23.json').read_bytes()));self.assertEqual(d['counts'],{'machine_provisional_not_admitted':61,'quarantine_label_disagreement':4})
    def test_erratum_not_rewrite(self):
        r=next(r for r in registry()['rows'] if r['case_id']=='a003_04');self.assertEqual(r['author_original_key'],'01U');self.assertEqual(r['author_corrected_key'],'N1U');self.assertIsNone(r['machine_unanimous_code']);self.assertEqual(r['observed_provider_labels']['deepseek']['code'],'01U')
    def test_equal_composite_not_full_unanimity(self):
        r=next(r for r in registry()['rows'] if r['case_id']=='a004_09');self.assertIsNotNone(r['machine_unanimous_code']);self.assertEqual(r['disposition'],'quarantine_label_disagreement')
    def test_all_not_admitted(self):
        rows=registry()['rows'];self.assertEqual(len(rows),65);self.assertEqual(len({r['root'] for r in rows}),14);self.assertTrue(all(not r['scientific_admission'] and r['exclude_future_calibration_holdout'] and not r['human_gold'] for r in rows))
if __name__=='__main__':unittest.main()
