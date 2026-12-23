import unittest
from a014_bea_source_intake import verify,screen,ROOT,RAW_SHA,URL,SUMMARY
class A014SourceIntake(unittest.TestCase):
    def test_source_pinned_and_nonoverlap(self):
        d=verify()
        self.assertEqual((d['known_roots'],d['known_components']),(49,48))
        self.assertFalse(d['prior_seen_check']['excluded'])
        self.assertTrue(d['exclude_future_calibration_holdout'])
        self.assertFalse(d['independence_claimed']);self.assertFalse(d['scientific_acceptance'])
        self.assertIn('superseded',SUMMARY)
    def test_exact_collision(self):
        for c in ({'root':ROOT},{'source_urls':[URL]},{'source_snapshot_sha256':RAW_SHA}):
            candidate=dict(root='new-test-root',aliases=[],source_urls=[],source_text='independent candidate',template_ids=["fresh-test-template"],template_skeleton='new skeleton',lineage_reviewed=True)
            candidate.update(c);x=screen(candidate);self.assertTrue(x['excluded']);self.assertFalse(x['admitted'])
