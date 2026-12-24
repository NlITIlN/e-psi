import json,unittest,base64,hashlib
from pathlib import Path
import seen_cache_batch_dev123 as m
R=Path(__file__).parent
P=R/'evidence/v36_dev124_current_batch_actual.json'
Q=R/'evidence/v36_dev124_current_batch_raw.json'
class TestCurrentBatchReceipt(unittest.TestCase):
    def test_exact_raw_receipt(self):
        a=P.read_bytes();b=Q.read_bytes()
        self.assertEqual(hashlib.sha256(a).hexdigest(),'6740dcffbf9be26d8748045f576136b2d23b595939cd91ade1c64b476386a612')
        self.assertEqual(hashlib.sha256(b).hexdigest(),'6791d487aaf7265a097db9373264a0cb2b7b0d047a7d858ed67655a4e0eea56e')
        d=json.loads(a);r=json.loads(b);self.assertEqual(r['result_sha256'],hashlib.sha256(a).hexdigest())
        for k in ('stdout','stderr','exit_file'):
            v=base64.b64decode(r[k]['base64'],validate=True)
            self.assertEqual(len(v),r[k]['bytes']);self.assertEqual(hashlib.sha256(v).hexdigest(),r[k]['sha256'])
        self.assertEqual(json.loads(base64.b64decode(r['stdout']['base64'])),d)
        self.assertEqual(base64.b64decode(r['stderr']['base64']),b'')
        self.assertEqual(base64.b64decode(r['exit_file']['base64']),b'0')
    def test_cached_matches_actual_and_new_reservations(self):
        d=json.loads(P.read_bytes());w=d['worker'];z={x['name']:x['result'] for x in w['results']}
        self.assertEqual(w['before'],w['after'])
        self.assertEqual(w['before']['tracked']['tracked_count'],1398)
        self.assertEqual(len(w['before']['external']),10)
        self.assertEqual(z['treasury_before'],m.current.verify_screen()['prior_result'])
        self.assertEqual(z['treasury_after']['direct_collisions'],[m.treasury.ROOT])
        self.assertEqual(z['nara_known']['direct_collisions'],[m.nara.ROOT])
        self.assertEqual(z['c46_known']['direct_collisions'],['fictional_filter_crack_c46'])
        self.assertEqual(z['unknown'],z['treasury_before'])
        self.assertEqual(len(w['stats']),21)
        self.assertTrue(all(x['computed']==1 for x in w['stats'].values()))
        self.assertEqual(sum(x['hits'] for x in w['stats'].values()),373)
        self.assertTrue(d['failed_closed_invalid'])
        self.assertTrue(all(not r['admitted'] and not r['independence_verified'] for r in z.values()))
    def test_duplicate_case_and_bad_stage_rejected(self):
        c=m.cases()
        for v in (c+[c[0]],[dict(c[0],stage='not_authorized')]):
            with self.assertRaises(ValueError):m.validate_cases(v)
if __name__=='__main__':unittest.main()
