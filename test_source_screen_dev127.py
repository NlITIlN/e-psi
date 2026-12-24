import unittest
import source_screen_dev127 as m
P=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
def blank():return dict(root='unrelated_test',aliases=[],source_urls=[],source_text='Unrelated invented text.',template_ids=['other_fixture'],template_skeleton='other structure',lineage_reviewed=True)
class TestNlmScreen(unittest.TestCase):
    def test_actual_scope(self):
        d=m.verify_screen()
        self.assertEqual(d['worker']['results'][0]['result'],P)
        self.assertEqual(len(d['local_nlm_before']),5)
    def test_known_relabelled_candidates(self):
        current=m.n.candidate()
        for k,v in [('root',current['root']),('aliases',[current['aliases'][0]]),('source_urls',[current['source_urls'][0]]),('source_snapshot_sha256',m.n.SOURCE_SHA),('template_ids',current['template_ids']),('source_text','wrapper '+current['source_text']+' suffix')]:
            c=blank();c[k]=v;z=m.apply_reservation(c,P)
            self.assertTrue(z['excluded'],k);self.assertEqual(z['direct_collisions'],[m.n.ROOT])
    def test_previous_reservation_preserved(self):
        c=blank();c['source_urls']=[m.old.t.URL]
        z=m.apply_reservation(c,m.old.apply_reservation(c,P))
        self.assertEqual(z['direct_collisions'],[m.old.t.ROOT])
    def test_policy_identity_separate(self):
        c=blank();c['source_urls']=[m.n.POLICY]
        self.assertTrue(m.policy_exposure(c));self.assertEqual(m.apply_reservation(c,P),P)
    def test_unknown_not_admitted(self):self.assertEqual(m.apply_reservation(blank(),P),P)
if __name__=='__main__':unittest.main()
