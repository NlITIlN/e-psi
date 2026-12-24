import unittest
from unittest.mock import patch
import source_screen_dev132 as m
from seen_cache_dev55 import unknown
NO=dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[])
class TestSourceScreen132(unittest.TestCase):
    def test_receipt_scope(self):
        z=m.verify_screen()
        self.assertEqual(len(z['worker']['results']),5)
        self.assertEqual(z['worker']['before'],z['worker']['after'])
        self.assertTrue(z['controls_verified'])
    def test_fda_reservation_paths(self):
        c=m.f.candidate()
        for k,value in [('root',c['root']),('source_urls',c['source_urls']),('aliases',c['aliases']),('source_snapshot_sha256',m.f.SOURCE_SHA),('source_text',c['source_text']),('template_ids',c['template_ids']),('template_skeleton',c['template_skeleton'])]:
            with self.subTest(k=k):
                x=unknown();x[k]=value
                z=m.apply_reservations(x,NO)
                self.assertEqual(z['direct_collisions'],[m.f.ROOT]);self.assertTrue(z['excluded'])
    def test_discovery_only_not_verified(self):
        for b in m.exposures():
            self.assertEqual(b['group'],'discovery_only_unverified')
            self.assertEqual(b['normalized_content_sha256'],[])
            for url in b['urls']:
                x=unknown();x['source_urls']=[url]
                self.assertEqual(m.apply_reservations(x,NO)['direct_collisions'],[b['root']])
    def test_policy_not_family(self):
        x=unknown();x['source_urls']=[m.f.POLICY,'https://about.usps.com/termsofuse.htm','https://www.ftc.gov/policy-notices/website-policy','https://www.archives.gov/global-pages/privacy.html']
        self.assertEqual(m.apply_reservations(x,NO),NO)
        self.assertEqual(len(m.policy_exposure(x)),4)
    def test_no_grants_and_pin(self):
        self.assertEqual(m.apply_reservations(unknown(),NO),NO)
        with patch.object(m,'PIN','0'*64):
            with self.assertRaisesRegex(ValueError,'screen pin'):m.reservation()
if __name__=='__main__':unittest.main()
