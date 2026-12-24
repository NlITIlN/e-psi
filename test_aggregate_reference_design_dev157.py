import json,unittest
from pathlib import Path
from collections import Counter
from aggregate_reference_design_dev157 import build,sha,canonical
D=Path(__file__).resolve().parent
class AggregateAuthorDraft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev157_aggregate_reference_receipt.json').read_bytes()))
    def test_binding_and_opaque_key(self):
        p=self.r['local_prompt_only'];k=self.r['local_author_key'];self.assertEqual([x['row_id'] for x in p],[x['row_id'] for x in k]);self.assertEqual(Counter(x['expected_author_label'] for x in k),{'faithful':4,'contradiction':4,'unsupported':4});self.assertTrue(all('expected_author_label' not in x and 'rationale' not in x for x in p));self.assertEqual(self.r['logical_key_sha256'],sha(canonical(k)))
        for s in self.r['challenge_scopes']:
            h=dict(s);pin=h.pop('reference_scope_sha256');self.assertEqual(sha(canonical(h)),pin)
    def test_nonidentification_witnesses(self):
        self.assertEqual(self.r['hypothetical_rounding_deltas'],['1257/10','12571/100']);self.assertEqual([x['overlap'] for x in self.r['hypothetical_flow_overlap_witnesses']],[4000,7853])
    def test_no_grants(self):
        for k in ('human_reference','independent_semantic_review','independence_verified','legal_clearance','candidate_dispatch_authorized','scientific_admission','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        self.assertEqual(self.r['new_model_calls'],0)
if __name__=='__main__':unittest.main()
