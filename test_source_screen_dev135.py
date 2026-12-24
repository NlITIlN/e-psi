import unittest
from unittest.mock import patch
import source_screen_dev135 as m
from seen_cache_dev55 import unknown
NO=dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[])
class TestSourceScreen135(unittest.TestCase):
    def test_receipt_scope(self):
        z=m.verify_screen()
        self.assertEqual(len(z['worker']['results']),5)
        self.assertEqual(z['worker']['before'],z['worker']['after'])
    def test_same_root_upgrade_paths(self):
        c=m.f.candidate()
        for k,value in [('root',c['root']),('source_urls',c['source_urls']),('aliases',c['aliases']),('source_snapshot_sha256',m.f.SOURCE_SHA),('source_snapshot_sha256',m.f.DICT_SHA),('source_text',c['source_text']),('template_ids',c['template_ids']),('template_skeleton',c['template_skeleton'])]:
            with self.subTest(k=k,value=value):
                x=unknown();x[k]=value
                z=m.apply_reservation(x,NO)
                self.assertEqual(z['direct_collisions'],[m.f.ROOT]);self.assertTrue(z['excluded'])
    def test_vintages_not_new_roots(self):
        for u in (m.f.R2001,m.f.R2006):
            x=unknown();x['source_urls']=[u]
            self.assertEqual(m.apply_reservation(x,NO)['direct_collisions'],[m.f.ROOT])
    def test_prior_reservation_not_duplicate(self):
        prev=dict(admitted=False,direct_collisions=[m.f.ROOT],excluded=True,independence_verified=False,linked_collisions=[])
        self.assertEqual(m.apply_reservation(m.f.candidate(),prev),prev)
    def test_policy_not_merge_and_pin(self):
        x=unknown();x['source_urls']=[m.f.POLICY];x['source_snapshot_sha256']=m.f.POLICY_SHA
        self.assertEqual(m.apply_reservation(x,NO),NO)
        self.assertEqual(len(m.policy_exposure(x)),1)
        with patch.object(m,'PIN','0'*64):
            with self.assertRaisesRegex(ValueError,'screen pin'):m.reservation()
if __name__=='__main__':unittest.main()
