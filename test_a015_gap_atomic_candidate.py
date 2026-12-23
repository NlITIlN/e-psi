import unittest
from a015_gap_atomic_candidate import build,verify,screen_a015,ROOT,TEMPLATE,CASES
class A015GapAtomicCandidate(unittest.TestCase):
    def test_exact_frozen_inputs(self):
        d,m,s=verify();self.assertEqual(d['unique_slots'],32);self.assertEqual(d['provider_votes'],96)
        self.assertEqual((s['known_roots'],s['known_components']),(50,49))
        self.assertEqual(sum(r['planned'] for r in m['packets'].values()),96)
    def test_atomic_distinction(self):
        k=build()['author_key']
        self.assertEqual(k['r1'],[['P','S'],['M','NA'],['M','NA'],['M','NA']])
        self.assertEqual(k['r2'][1],['P','C'])
        self.assertEqual(k['r3'][2:], [['P','U'],['P','C']])
        self.assertEqual(k['r4'][2],['P','U'])
        self.assertEqual(k['r5'][2:], [['M','NA'],['P','S']])
        self.assertEqual(k['e1'],[['P','S']]*4)
        self.assertEqual(k['e2'],[['P','C']]*4)
    def test_exclusion(self):
        base=dict(root='new_unknown',aliases=[],source_urls=[],source_text='different',template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
        self.assertTrue(screen_a015(dict(base,root=ROOT))['excluded'])
        self.assertTrue(screen_a015(dict(base,template_ids=[TEMPLATE]))['excluded'])
        self.assertTrue(screen_a015(dict(base,source_text=CASES[0][2]))['excluded'])
        self.assertFalse(screen_a015(base)['admitted'])