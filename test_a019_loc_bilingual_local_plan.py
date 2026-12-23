import unittest
from a019_loc_bilingual_local_plan import load,MODELS,ROOT
class A019LocalPlan(unittest.TestCase):
    def test_fixed_census(self):
        p,k,m,s=load()
        self.assertEqual(len(p),12);self.assertEqual(sum(len(x['slots']) for x in k),42)
        self.assertEqual({x['root'] for x in p},{ROOT});self.assertEqual(m['source_families'],1)
        self.assertEqual(len({x['dispatch_id'] for x in p}),12)
    def test_matched_questions(self):
        p,k,m,s=load()
        mapping={tag:{x['label']:x['payload']['messages'][0]['content'] for x in p if x['model']==tag} for tag in MODELS}
        self.assertEqual(mapping['1.7b'],mapping['8b'])
    def test_keys_separate_from_payload(self):
        p,k,m,s=load()
        self.assertEqual({x['dispatch_id'] for x in p},{x['dispatch_id'] for x in k})
        for row in p:
            self.assertNotIn('slots',row);self.assertNotIn('key',row['payload'])
            self.assertFalse(row['payload']['cache_prompt'])
    def test_scope_and_reservation(self):
        p,k,m,s=load()
        self.assertFalse(m['external_review_authorized']);self.assertFalse(m['actual_dispatch'])
        self.assertTrue(m['dev75_priority']);self.assertTrue(m['dispatch_requires_safe_resource_check'])
        self.assertFalse(s['actual_dispatch']);self.assertEqual(len(s['blocks']),1)
        self.assertEqual(len(s['source_snapshot_sha256s']),2)
    def test_reservation_rejects_both_editions_and_wrapped_prompt(self):
        from a019_loc_bilingual_local_plan import add_reservation
        p,k,m,s=load()
        prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
        fresh=dict(root='new-test-root',aliases=[],source_urls=[],source_text='independent candidate',template_ids=['fresh-template'],template_skeleton='fresh skeleton',lineage_reviewed=True)
        for h in s['source_snapshot_sha256s']:
            self.assertEqual(add_reservation(dict(fresh,source_snapshot_sha256=h),prior)['direct_collisions'],[ROOT])
        text='Context '+p[0]['payload']['messages'][0]['content']+' Footer'
        self.assertEqual(add_reservation(dict(fresh,source_text=text),prior)['direct_collisions'],[ROOT])
        self.assertFalse(add_reservation(fresh,prior)['excluded'])
