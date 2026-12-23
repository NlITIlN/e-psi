import json,unittest
from unittest.mock import patch
import readiness_snapshot_dev115 as m
from readiness_dev35 import check
class TestActualReadiness(unittest.TestCase):
    def test_exact_persisted_snapshot(self):
        d=m.report()
        self.assertEqual(d,json.loads((m.R/'evidence/v36_dev115_actual_readiness.json').read_bytes()))
    def test_scope_and_actual_gate(self):
        d=m.report();g=d['gates'];r=d['readiness']
        self.assertEqual([k for k,v in g.items() if v['status'] is True],['artifact_lock_verified','holdout_access_not_used'])
        self.assertEqual(len(r['failed']),8);self.assertEqual(len(r['unverified']),5)
        self.assertIsNone(r['trace_route']);self.assertFalse(r['technical_candidate_complete'])
        self.assertEqual(d['counts']['scientific_admitted'],0)
        self.assertFalse(r['methodological_readiness_candidate'])
    def test_approval_of_candidate_alone_is_not_readiness(self):
        d=m.report();e={k:v['status'] for k,v in d['gates'].items()}
        e['successor_explicitly_adopted']=True
        self.assertIsNone(check(e)['trace_route'])
        e['successor_trace_equivalence_reviewed']=True
        r=check(e);self.assertEqual(r['trace_route'],'successor')
        self.assertFalse(r['technical_candidate_complete']);self.assertFalse(r['methodological_readiness_candidate'])
        self.assertFalse(r['holdout_access'])
    def test_pin_mismatch_blocks(self):
        pins=dict(m.PINS);pins[next(iter(pins))]='0'*64
        with patch.object(m,'PINS',pins):
            with self.assertRaisesRegex(ValueError,'pinned evidence changed'):
                m.report()
if __name__=='__main__':unittest.main()
