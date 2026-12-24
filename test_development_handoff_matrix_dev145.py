import json,unittest
from unittest.mock import patch
import development_handoff_matrix_dev145 as m
class TestDevelopmentHandoff(unittest.TestCase):
    def test_exact_replay(self):
        p=m.D/'evidence/v36_dev145_development_handoff_matrix.json' if (m.D/'evidence').is_dir() else m.D/'v36_dev145_development_handoff_matrix.json'
        self.assertEqual(m.report(),json.loads(p.read_bytes()))
    def test_counts_and_scope(self):
        d=m.report()
        self.assertEqual((d['known_components_represented'],d['provisional_candidates'],d['seen_candidate_records'],d['source_draft_variants']),(3,5,8,48))
        self.assertEqual(len(d['required_future_scientific_gates']),7)
        for row in d['rows']:
            bare={k:v for k,v in row.items() if k!='matrix_scope_sha256'}
            self.assertEqual(m.sha(m.canonical(bare)),row['matrix_scope_sha256'])
            self.assertEqual(len(row['challenge_scope_hashes']),2)
            self.assertTrue(row['seen'])
            self.assertFalse(any(row[k] for k in ('future_blind_holdout_eligible','future_calibration_eligible','independence_verified','source_specific_independent_reference','human_reference','candidate_dispatch_authorized','scientific_admission')))
    def test_no_grants_and_pin(self):
        d=m.report()
        for k in ('future_blind_holdout_eligible_n','future_calibration_eligible_n','science_admitted_n','local_model_dispatch_authorized_n'):self.assertEqual(d[k],0)
        self.assertFalse(d['actual_source_independent_review_completed'])
        for k in ('model_training','scientific_acceptance','independence_verified','legal_clearance','human_reference','calibration_access','holdout_access'):self.assertIs(d[k],False)
        with patch.object(m,'REFPIN','0'*64):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
if __name__=='__main__':unittest.main()
