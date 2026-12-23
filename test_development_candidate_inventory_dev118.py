import json,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import development_candidate_inventory_dev118 as m
class TestDevelopmentInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=m.report()
    def test_exact_persisted_replay(self):
        self.assertEqual(self.d,json.loads((m.R/'evidence/v36_dev118_development_candidate_inventory.json').read_bytes()))
    def test_actual_counts_and_lineage(self):
        c=self.d['counts']
        self.assertEqual((c['seen_records'],c['captured_candidate_records'],c['verified_original_documents'],c['represented_known_components'],c['unassigned_provisional_candidates'],c['scientific_admitted']),(26,4,5,3,1,0))
        loc=next(x for x in self.d['candidates'] if x['root'].startswith('loc_'))
        self.assertEqual(len(loc['originals']),2)
        eia=next(x for x in self.d['candidates'] if x['root'].startswith('eia_'))
        self.assertEqual(eia['known_component'],'eia_electricity_2023_feb2024')
        nara=next(x for x in self.d['candidates'] if x['root'].startswith('nara_'))
        self.assertIsNone(nara['known_component'])
    def test_scope_and_no_grant(self):
        for row in self.d['candidates']:
            bare={k:v for k,v in row.items() if k!='scope_sha256'}
            self.assertEqual(m.sha(m.canonical(bare)),row['scope_sha256'])
            self.assertTrue(row['seen'] and row['exclude_future_calibration_holdout'])
            self.assertFalse(any(row[k] for k in ('independence_verified','legal_clearance','human_reference','scientific_admission')))
        for k in ('candidate_dispatch_authorized','scientific_acceptance','model_training','calibration_access','holdout_access'):self.assertFalse(self.d[k])
        self.assertIn('policy document',self.d['verified_prior_policy_document']['kind'])
    def test_modified_or_absent_original_fails_closed(self):
        record={'bytes':3,'sha256':m.sha(b'abc'),'url':'synthetic'}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            with self.assertRaises(FileNotFoundError):m.verify_file(p,'a.test',record)
            (p/'a.test').write_bytes(b'abx')
            with self.assertRaisesRegex(ValueError,'byte mismatch'):m.verify_file(p,'a.test',record)
            (p/'a.test').write_bytes(b'abc')
            self.assertTrue(m.verify_file(p,'a.test',record)['verified'])
            with self.assertRaises(ValueError):m.verify_file(p,'../a.test',record)
    def test_prior_pin_mismatch(self):
        pins=dict(m.PINS);pins[next(iter(pins))]='0'*64
        with patch.object(m,'PINS',pins):
            with self.assertRaisesRegex(ValueError,'pin changed'):m.report()
if __name__=='__main__':unittest.main()
