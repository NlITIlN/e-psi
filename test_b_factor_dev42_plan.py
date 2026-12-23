import unittest
from b_factor_dev42_plan import load,screen,ROOT,GRAMMARS,ARMS,CONDS
from b_seed_covariance_dev39_plan import load as prior
class BFactorPlan(unittest.TestCase):
    def test_exact_frozen_plan(self):
        p,k,m=load();self.assertEqual(len(p),72);self.assertEqual(len(k),72)
        b={r['dispatch_id']:r for r in prior()[0]}
        for r in p:
            old=b[r['baseline_dispatch_id']]['payload']
            if r['condition']=='grid':self.assertEqual(r['payload'],old)
            else:
                self.assertEqual({k:v for k,v in r['payload'].items() if k!='messages'},{k:v for k,v in old.items() if k!='messages'})
                self.assertNotEqual(r['payload']['messages'],old['messages'])
        self.assertNotEqual(GRAMMARS['grid'],GRAMMARS['stats'])
        self.assertFalse(m['scientific_acceptance'])
    def test_new_prompts_excluded(self):
        p,_,_=load();row=next(r for r in p if r['condition']=='stats')
        c=dict(root='new_unknown',aliases=[],source_urls=[],source_text=row['payload']['messages'][0]['content'],
               template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
        self.assertIn(ROOT,screen(c)['direct_collisions'])