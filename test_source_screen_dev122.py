import unittest
from copy import deepcopy
import source_screen_dev122 as m
P=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
def blank():
    return dict(root='unrelated_test',aliases=[],source_urls=[],source_text='An unrelated invented text.',template_ids=['other_fixture'],template_skeleton='other structure',lineage_reviewed=True)
class TestTreasuryReservation(unittest.TestCase):
    def test_raw_actual_receipt(self):
        d=m.verify_screen()
        self.assertEqual(d['prior_result'],P);self.assertEqual(d['before'],d['after'])
    def test_known_relabelled_candidates(self):
        current=m.t.candidate()
        for k,v in [('root',current['root']),('aliases',[current['aliases'][0]]),('source_urls',[current['source_urls'][0]]),('source_snapshot_sha256',m.t.PDF_SHA),('template_ids',current['template_ids']),('source_text','wrapper '+current['source_text']+' suffix')]:
            c=blank();c[k]=v
            z=m.apply_reservation(c,P)
            self.assertTrue(z['excluded'],k);self.assertEqual(z['direct_collisions'],[m.t.ROOT])
            self.assertFalse(z['admitted']);self.assertFalse(z['independence_verified'])
    def test_unknown_not_admitted(self):
        self.assertEqual(m.apply_reservation(blank(),P),P)
    def test_policy_not_source_alias(self):
        c=blank();c['source_urls']=['https://fiscaldata.treasury.gov/api-documentation/']
        self.assertTrue(m.policy_exposure(c))
        self.assertEqual(m.apply_reservation(c,P),P)
    def test_prior_linked_not_erased(self):
        prior=dict(P,excluded=True,linked_collisions=['other_root'])
        z=m.apply_reservation(blank(),prior)
        self.assertEqual(z['linked_collisions'],['other_root']);self.assertTrue(z['excluded'])
if __name__=='__main__':unittest.main()
