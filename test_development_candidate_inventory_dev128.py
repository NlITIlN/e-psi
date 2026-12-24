import json,unittest
from unittest.mock import patch
import development_candidate_inventory_dev128 as m
class TestDevelopmentInventoryDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=m.report()
    def test_exact_replay(self):
        self.assertEqual(self.d,json.loads((m.R/'evidence/v36_dev128_development_inventory_delta.json').read_bytes()))
    def test_frozen_parent_and_counts(self):
        a=m.load(next(iter(m.PINS)))
        self.assertEqual(self.d['candidates'][:4],a['candidates'])
        c=self.d['counts']
        self.assertEqual((c['seen_records'],c['captured_candidate_records'],c['verified_original_documents'],
                          c['represented_known_components'],c['unassigned_provisional_candidates'],c['scientific_admitted']),(28,6,7,3,3,0))
        self.assertEqual(self.d['historical_dev104_seen_records'],26)
        self.assertEqual((c['historical_hash_only'],c['historical_summary_only'],c['prior_restricted_roots']),(4,18,6))
    def test_policy_separation(self):
        p={x['sha256'] for x in self.d['policy_exposure_documents']}
        s={x['sha256'] for r in self.d['candidates'] for x in r['originals']}
        self.assertEqual((len(p),len(s)),(3,7))
        self.assertFalse(p & s)
        self.assertNotIn(self.d['treasury_visual_derivative']['sha256'],s|p)
        self.assertTrue(self.d['treasury_policy_observation_only'])
    def test_each_scope_and_no_grants(self):
        for row in self.d['candidates']:
            bare={k:v for k,v in row.items() if k!='scope_sha256'}
            self.assertEqual(m.v.sha(m.v.canonical(bare)),row['scope_sha256'])
            self.assertTrue(row['seen'] and row['exclude_future_calibration_holdout'])
            self.assertFalse(any(row[k] for k in ('independence_verified','legal_clearance','human_reference','scientific_admission')))
        for row in self.d['candidates'][4:]:
            self.assertIsNone(row['known_component'])
            self.assertEqual(row['historical_screen_state'],'no_match_not_admission')
        for k in ('scientific_admission','scientific_acceptance','independence_verified','legal_clearance','human_reference','candidate_dispatch_authorized','model_training','calibration_access','holdout_access'):
            self.assertIs(self.d[k],False)
        self.assertEqual(self.d['new_model_calls'],0)
    def test_pin_mismatch(self):
        pins=dict(m.PINS);pins[next(iter(pins))]='0'*64
        with patch.object(m,'PINS',pins):
            with self.assertRaisesRegex(ValueError,'receipt pin'):m.report()
if __name__=='__main__':unittest.main()
