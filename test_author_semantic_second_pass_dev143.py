import json,unittest
from unittest.mock import patch
import author_semantic_second_pass_dev143 as m
class TestAuthorSecondPass(unittest.TestCase):
    def test_exact_replay(self):
        path=m.D/'evidence/v36_dev143_author_second_pass_receipt.json' if (m.D/'evidence').is_dir() else m.D/'v36_dev143_author_second_pass_receipt.json'
        self.assertEqual(m.report(),json.loads(path.read_bytes()))
    def test_review_coverage_and_prospective_scope(self):
        d=m.report()
        self.assertEqual((d['challenge_count'],d['statement_count']),(16,48))
        self.assertEqual([x['id'] for x in d['prospective_changes']],['FDA_stock_vs_annual_unique','FTC_dictionary_denominator_conflict'])
        self.assertTrue(d['historical_labels_unchanged'])
    def test_witnesses(self):
        z=m.witnesses()
        self.assertEqual(z['fda_child_union_witnesses'],[314,137])
        self.assertEqual(z['fda_stock_union_witnesses'],[1480,16223])
        self.assertFalse(z['fda_full_period_union_upper_identified'])
        self.assertEqual(z['ftc_round_to_nearest'],z['ftc_truncation'])
        self.assertFalse(z['ftc_actual_derivation_identified'] or z['nara_actual_denominator_identified'])
    def test_no_grants_and_pin(self):
        r=m.report()
        for k in ('independent_semantic_review','human_reference','independence_verified','legal_clearance','candidate_dispatch_authorized','scientific_admission','scientific_acceptance','model_training','calibration_access','holdout_access'):self.assertIs(r[k],False)
        self.assertEqual(r['new_model_calls'],0)
        with patch.object(m,'LPIN','0'*64):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
if __name__=='__main__':unittest.main()
