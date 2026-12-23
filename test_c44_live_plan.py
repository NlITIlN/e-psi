import unittest
from c44_live_plan import load,screen_c44,TEMPLATE
from collections import Counter
class C44Plan(unittest.TestCase):
    def test_roster(self):
        p,m,s=load();self.assertEqual(len(p),16);self.assertEqual(len(set(x['dispatch_id'] for x in p)),16)
        self.assertEqual(set(Counter((r['model'],r['private']['root'],r['private']['z'],r['private']['u']) for r in p).values()),{1})
        for r in p:
            a=r['private'];self.assertEqual(Counter(x['polarity'] for x in a['facts']),{'neutral':2,'adverse':2})
            self.assertTrue(all(x['components'] for x in a['facts']))
            self.assertFalse(r['payload']['cache_prompt'])
        self.assertEqual((s['known_roots'],s['known_components']),(53,51))
    def test_seen(self):
        p,_,_=load();r=p[0]
        c=dict(root='new_unknown',aliases=[],source_urls=[],source_text=r['private']['dossier'],template_ids=['new_unknown'],template_skeleton='new skeleton',lineage_reviewed=True)
        self.assertIn(r['private']['root'],screen_c44(c)['direct_collisions'])