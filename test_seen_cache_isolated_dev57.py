import unittest,copy
from unittest.mock import patch
import seen_cache_isolated_dev57 as d
from b_runner_dev01 import strict_json
class IsolationTests(unittest.TestCase):
    def test_bad_roster(self):
        with self.assertRaises(ValueError):d.validate_cases([])
        q=[dict(name='x',candidate=d.unknown())]*2
        with self.assertRaises(ValueError):d.validate_cases(q)
    def test_parent_drift_before_patch(self):
        with patch.object(d,'fingerprint',return_value={'different':True}):
            with self.assertRaisesRegex(ValueError,'parent/child input drift'):
                d.worker(dict(cases=d.cases(),fingerprint={'expected':True},worker_sha256=d.sha(d.SELF.read_bytes())))
    @unittest.skipUnless(d.OUT.exists(),'actual worker receipt pending')
    def test_actual(self):
        x=strict_json(d.OUT.read_bytes());a,b=x['workers'];self.assertEqual(a['results'],b['results']);self.assertEqual(a['before'],a['after']);self.assertEqual(b['before'],b['after']);self.assertTrue(x['failed_closed_invalid']);self.assertFalse(x['admitted']);self.assertEqual([r['result']['excluded'] for r in a['results']],[True,True,False]);self.assertTrue(all(y['computed']==1 for z in (a,b) for y in z['stats'].values()))
if __name__=='__main__':unittest.main()
