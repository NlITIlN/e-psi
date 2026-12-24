import unittest
from source_screen_dev161 import *
from seen_cache_dev55 import unknown
NO=dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
class Discovery161(unittest.TestCase):
    def test_denial_and_no_hash(self):self.assertEqual(len(verify()),5);self.assertEqual(len(exposures()),3);self.assertTrue(all(x['normalized_content_sha256']==[] for x in exposures()))
    def test_url_reservations_and_no_admission(self):
        for b in exposures():
            c=unknown();c['source_urls']=[b['urls'][0]];r=apply_reservations(c,NO);self.assertIn(b['root'],r['direct_collisions']);self.assertFalse(r['admitted']);self.assertFalse(r['independence_verified'])
    def test_policy_distinct_and_unknown(self):
        c=unknown();c['source_urls']=['https://www.gao.gov/copyright'];self.assertEqual(apply_reservations(c,NO),NO);self.assertEqual(len(policy_exposure(c)),1);self.assertEqual(apply_reservations(unknown(),NO),NO)
if __name__=='__main__':unittest.main()
