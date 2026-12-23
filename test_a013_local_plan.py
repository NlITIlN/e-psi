import unittest
from fractions import Fraction as F
from a013_local_plan import cases,load,seen_verify,screen_latest,ROOT,TEMPLATE
class A013Plan(unittest.TestCase):
    def test_exact_oracles(self):
        c,k=cases();self.assertEqual(len(c),6);self.assertEqual(sum(len(x['slots']) for x in c.values()),18)
        self.assertEqual((F(833)-771)/771*100,F(6200,771));self.assertEqual(F(11240,833),F('11.24')/F('83.3')*100)
        self.assertEqual(F(11290,833),F('11.29')/F('83.3')*100);self.assertEqual(F(1200,833),F('1.2')/F('83.3')*100)
        self.assertEqual((F('95.8')-F('83.3'),F('84.5')-F('83.3')),(F('12.5'),F('1.2')))
    def test_frozen_plan(self):
        p,k,m=load();self.assertEqual((len(p),m['unique_slots_planned'],m['provider_votes_planned']),(12,36,108));self.assertFalse(m['model_training']);self.assertFalse(m['scientific_acceptance'])
        self.assertTrue(all(r['payload']['cache_prompt'] is False for r in p))
    def test_prompt_only_exclusion(self):
        p,_,_=load();d=seen_verify();self.assertEqual(len(d['normalized_prompt_sha256']),6)
        for s in {r['payload']['messages'][0]['content'] for r in p}:
            x=dict(root='new_unknown',aliases=[],source_urls=[],source_text=s,template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
            self.assertIn(ROOT,screen_latest(x)['direct_collisions']);self.assertFalse(screen_latest(x)['admitted'])
