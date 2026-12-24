import json,unittest
from unittest.mock import patch
from pathlib import Path
import development_handoff_matrix_dev171 as m
D=Path(__file__).resolve().parent
class Handoff171(unittest.TestCase):
    def test_exact_replay(self):
        p=D/'evidence/v36_dev171_development_handoff_matrix.json' if (D/'evidence').is_dir() else D/'v36_dev171_development_handoff_matrix.json'
        self.assertEqual(m.report(),json.loads(p.read_bytes()))
    def test_append_only(self):
        d=m.report();p=m.read_pin(next(iter(m.PINS)))
        self.assertEqual(d['rows'][:8],p['rows'])
        self.assertEqual((d['known_components_represented'],d['provisional_candidates'],d['seen_candidate_records'],d['source_draft_variants'],d['discovery_excluded_count']),(3,9,12,72,8))
        for row in d['rows']:
            bare=dict(row);h=bare.pop('matrix_scope_sha256');self.assertEqual(m.sha(m.canonical(bare)),h)
            self.assertEqual(len(row['challenge_scope_hashes']),2)
            self.assertEqual(row['draft_variants'],6)
    def test_no_grants(self):
        d=m.report()
        for row in d['rows']:
            self.assertTrue(row['seen'])
            self.assertFalse(any(row[k] for k in ('future_blind_holdout_eligible','future_calibration_eligible','independence_verified','source_specific_independent_reference','human_reference','candidate_dispatch_authorized','scientific_admission')))
        for k in ('future_blind_holdout_eligible_n','future_calibration_eligible_n','science_admitted_n','local_model_dispatch_authorized_n'):self.assertEqual(d[k],0)
        for k in ('model_training','scientific_acceptance','independence_verified','legal_clearance','human_reference','calibration_access','holdout_access','actual_source_independent_review_completed'):self.assertIs(d[k],False)
    def test_wrong_pin_denied(self):
        with patch.dict(m.PINS,{next(iter(m.PINS)):'0'*64}):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
if __name__=='__main__':unittest.main()
