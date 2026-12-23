import unittest
from a013_bts_source_intake import verify,screen,candidate,ROOT,RAW_SHA
class SourceIntake(unittest.TestCase):
    def test_receipt(self):
        d=verify();self.assertEqual((d['known_roots'],d['known_components']),(48,47));self.assertFalse(d['prior_seen_check']['excluded']);self.assertFalse(d['scientific_acceptance'])
    def test_exclude(self):
        self.assertIn(ROOT,screen(candidate())['direct_collisions'])
        x=dict(root='new_alias',aliases=[],source_urls=[],source_text='unknown text',template_ids=['new template'],template_skeleton='new skeleton',lineage_reviewed=True,source_snapshot_sha256=RAW_SHA)
        self.assertIn(ROOT,screen(x)['direct_collisions']);self.assertFalse(screen(x)['admitted'])
