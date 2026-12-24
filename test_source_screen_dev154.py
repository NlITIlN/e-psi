import unittest
from source_screen_dev154 import *
from seen_cache_dev55 import unknown
class TestAggregateReservations(unittest.TestCase):
    def test_exact_pins_and_actual_no_match(self):
        d=verify_screen();self.assertEqual(d['worker']['results'][0]['result'],NO);self.assertEqual(d['worker']['results'][1]['result'],NO)
    def test_raw_alternate_format(self):
        for file in ('ncua_q4_2025_release_candidate_20261224.html','ncua_q4_2025_summary_candidate_20261224.pdf','blm_wild_horse_burro_candidate_20261224.html'):
            c=unknown();c['source_snapshot_sha256']=PINS[file];r=apply_reservations(c,NO);self.assertTrue(r['excluded']);self.assertFalse(r['admitted']);self.assertEqual(len(r['direct_collisions']),1)
    def test_discovery_only_urls(self):
        for e in exposures():
            c=unknown();c['source_urls']=[e['urls'][0]];r=apply_reservations(c,NO);self.assertIn(e['root'],r['direct_collisions']);self.assertFalse(r['admitted']);self.assertEqual(e['normalized_content_sha256'],[])
    def test_policy_not_source_identity(self):
        c=unknown();c['source_urls']=['https://www.ssa.gov/websitepolicies.htm'];self.assertEqual(apply_reservations(c,NO),NO);self.assertEqual(len(policy_exposure(c)),1)
    def test_summary_and_alias_reserved(self):
        for a in actual.candidates():
            c=unknown();c['source_text']=a['source_text'];r=apply_reservations(c,NO);self.assertIn(a['root'],r['direct_collisions']+r['linked_collisions'])
        self.assertEqual(apply_reservations(unknown(),NO),NO)
if __name__=='__main__':unittest.main()
