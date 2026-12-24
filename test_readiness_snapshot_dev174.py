import json,unittest
from unittest.mock import patch
import readiness_snapshot_dev174 as m
from readiness_dev35 import check
class Readiness174(unittest.TestCase):
    def test_exact_replay(self):self.assertEqual(m.report(),json.loads((m.R/'evidence/v36_dev174_actual_readiness.json').read_bytes()))
    def test_counts_distinguished(self):
        d=m.report();c=d['counts']
        self.assertEqual((c['formal_unique'],c['standalone_formal_new'],c['standalone_formal_integrated']),(410,45,False))
        self.assertEqual((c['full_python_total'],c['full_python_passed'],c['full_python_skip']),(1241,1240,1))
        self.assertEqual((c['seen_records'],c['captured_candidates'],c['verified_originals'],c['discovery_only_roots'],c['author_variants'],c['scientific_admitted']),(34,12,14,8,72,0))
    def test_no_readiness_upgrade(self):
        d=m.report();r=d['readiness'];self.assertEqual(len(r['failed']),8);self.assertEqual(len(r['unverified']),5)
        self.assertIsNone(r['trace_route']);self.assertFalse(r['technical_candidate_complete']);self.assertFalse(r['methodological_readiness_candidate'])
        for k in ('science_approval','model_training','calibration_access','holdout_access','source_dispatch'):self.assertIs(d[k],False)
        e={k:v['status'] for k,v in d['gates'].items()};e['successor_explicitly_adopted']=True
        self.assertIsNone(check(e)['trace_route'])
    def test_wrong_pin_denied(self):
        with patch.dict(m.PINS,{next(iter(m.PINS)):'0'*64}):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
if __name__=='__main__':unittest.main()
