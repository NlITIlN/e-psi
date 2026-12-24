import unittest
from source_screen_dev165 import *
from seen_cache_dev55 import unknown
class EuropeanReservations(unittest.TestCase):
    def test_exact_pins_and_actual_no_match(self):
        d=verify_screen();self.assertEqual(d['worker']['results'][0]['result'],NO);self.assertEqual(d['worker']['results'][1]['result'],NO)
    def test_raw_and_related_seen_urls(self):
        for a,b in zip(actual.candidates(),reservations(),strict=True):
            c=unknown();c['source_snapshot_sha256']=a['source_snapshot_sha256'];self.assertIn(a['root'],apply_reservations(c,NO)['direct_collisions'])
            c=unknown();c['source_urls']=[b['urls'][-1]];self.assertIn(a['root'],apply_reservations(c,NO)['direct_collisions'])
    def test_summary_and_unknown(self):
        for a in actual.candidates():
            c=unknown();c['source_text']=a['source_text'];r=apply_reservations(c,NO);self.assertIn(a['root'],r['direct_collisions']+r['linked_collisions']);self.assertFalse(r['admitted'])
        self.assertEqual(apply_reservations(unknown(),NO),NO)
    def test_policy_not_source_identity(self):
        c=unknown();c['source_urls']=['https://ec.europa.eu/eurostat/help/copyright-notice'];self.assertEqual(apply_reservations(c,NO),NO);self.assertEqual(len(policy_exposure(c)),1)
if __name__=='__main__':unittest.main()
