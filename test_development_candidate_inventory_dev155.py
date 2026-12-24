import json,unittest
from pathlib import Path
from development_candidate_inventory_dev155 import report,load,PINS
from development_candidate_inventory_dev118 import canonical,sha
D=Path(__file__).resolve().parent
class Inventory155(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev155_development_inventory.json').read_bytes()))
    def test_append_only_prior(self):
        p=load(next(iter(PINS)));self.assertEqual(self.r['candidates'][:8],p['candidates']);self.assertEqual(self.r['policy_exposure_documents'][:5],p['policy_exposure_documents']);self.assertEqual(self.r['metadata_dictionary'],p['metadata_dictionary'])
    def test_scope_and_counts(self):
        c=self.r['counts'];self.assertEqual((c['seen_records'],c['captured_candidate_records'],c['verified_original_documents'],c['represented_known_components'],c['unassigned_provisional_candidates'],c['verified_policy_documents'],c['discovery_only_remaining_roots']),(32,10,12,3,7,7,5));self.assertEqual([len(x['originals']) for x in self.r['candidates'][-2:]],[2,1]);self.assertEqual(len(self.r['ncua_pdf_derivatives']),4)
        for row in self.r['candidates']:
            h=dict(row);digest=h.pop('scope_sha256');self.assertEqual(sha(canonical(h)),digest);self.assertTrue(row['seen'] and row['exclude_future_calibration_holdout']);self.assertFalse(row['scientific_admission'])
    def test_discovery_separate_and_no_admission(self):
        self.assertFalse(set(self.r['discovery_only_roots'])&{x['root'] for x in self.r['candidates']})
        for k in ('scientific_admission','independence_verified','legal_clearance','human_reference','candidate_dispatch_authorized','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        self.assertEqual(self.r['new_model_calls'],0)
if __name__=='__main__':unittest.main()
