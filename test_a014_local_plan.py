import unittest
from fractions import Fraction as F
from a014_local_plan import cases,load,seen_verify,screen_latest,ROOT
class A014Plan(unittest.TestCase):
    def test_exact_oracles(self):
        c,k=cases();self.assertEqual(len(c),6);self.assertEqual(sum(len(x['slots']) for x in c.values()),18)
        self.assertEqual((F('2.4')-F('2.3'))/F('2.3')*100,F(100,23))
        self.assertEqual((F('2.4')+F('4.5'))/2,F('3.45'))
        self.assertEqual(F('204.7')-F('-15.0'),F('219.7'))
    def test_frozen_plan(self):
        p,k,m=load();self.assertEqual((len(p),m['unique_slots_planned'],m['provider_votes_planned']),(12,36,108))
        self.assertFalse(m['model_training']);self.assertFalse(m['scientific_acceptance'])
        self.assertTrue(all(r['payload']['cache_prompt'] is False for r in p))
    def test_prompt_only_exclusion(self):
        p,_,_=load();d=seen_verify();self.assertEqual(len(d['normalized_prompt_sha256']),6)
        for s in {r['payload']['messages'][0]['content'] for r in p}:
            x=dict(root='new_unknown',aliases=[],source_urls=[],source_text=s,template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
            self.assertIn(ROOT,screen_latest(x)['direct_collisions']);self.assertFalse(screen_latest(x)['admitted'])
