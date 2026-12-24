import json,unittest
from pathlib import Path
from development_candidate_inventory_dev166 import report,load,PINS
from development_candidate_inventory_dev118 import canonical,sha
D=Path(__file__).resolve().parent
class Inventory166(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev166_development_inventory.json').read_bytes()))
    def test_append_only_prior(self):
        p=load(next(iter(PINS)))
        self.assertEqual(self.r['candidates'][:10],p['candidates'])
        self.assertEqual(self.r['policy_exposure_documents'][:7],p['policy_exposure_documents'])
        self.assertEqual(self.r['discovery_only_roots'][:5],p['discovery_only_roots'])
        for k in ('ncua_pdf_derivatives','treasury_visual_derivative','metadata_dictionary','rendered_crosschecks_not_originals'):self.assertEqual(self.r[k],p[k])
    def test_scope_and_counts(self):
        c=self.r['counts'];self.assertEqual(tuple(c[k] for k in ('seen_records','captured_candidate_records','verified_original_documents','represented_known_components','unassigned_provisional_candidates','verified_policy_documents','discovery_only_remaining_roots')),(34,12,14,3,9,8,8))
        for row in self.r['candidates']:
            h=dict(row);digest=h.pop('scope_sha256');self.assertEqual(sha(canonical(h)),digest)
            self.assertTrue(row['seen'] and row['exclude_future_calibration_holdout']);self.assertFalse(row['scientific_admission'])
    def test_no_grants(self):
        self.assertFalse(set(self.r['discovery_only_roots'])&{x['root'] for x in self.r['candidates']})
        for k in ('scientific_admission','independence_verified','legal_clearance','human_reference','candidate_dispatch_authorized','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        self.assertEqual(self.r['new_model_calls'],0)
if __name__=='__main__':unittest.main()
