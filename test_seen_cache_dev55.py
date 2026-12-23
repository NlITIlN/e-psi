import copy,unittest
from unittest.mock import patch
import seen_cache_dev55 as r
from b_runner_dev01 import strict_json
class CacheTest(unittest.TestCase):
    def test_receipt(self):
        d=strict_json((r.BASE/'evidence/v36_seen_cache_dev55_audit.json').read_bytes())
        self.assertEqual(d['before'],d['after'])
        self.assertTrue(all(x['computed']==1 for x in d['validators'].values()))
        self.assertEqual(d['outputs'][0]['result'],strict_json((r.BASE/'evidence/v36_c_blind_packet_seen_dev52_full_chain.json').read_bytes())['new'])
        self.assertFalse(d['outputs'][1]['result']['admitted'])
    def test_artifact_change_fails(self):
        with patch.object(r,'fingerprint',side_effect=[{'sha':'old'},{'sha':'changed'}]):
            with self.assertRaises(ValueError):r.audit([])
    def test_cached_copy_and_restore(self):
        import eval_exclusion_extension_dev06 as a
        orig=a.verify
        with r.cached_validators() as stats:
            x=a.verify(); expected=copy.deepcopy(x);x['tamper_test']=True
            y=a.verify();self.assertEqual(y,expected);self.assertNotIn('tamper_test',y)
            self.assertTrue(stats['eval_exclusion_extension_dev06.verify']['hits']>=1)
        self.assertIs(a.verify,orig)
    def test_invalid_lineage_not_bypassed(self):
        c=r.unknown();c['lineage_reviewed']=False
        with self.assertRaises(ValueError):r.audit([('invalid',c)])
if __name__=='__main__':unittest.main()
