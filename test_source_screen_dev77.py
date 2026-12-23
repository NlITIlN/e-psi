import unittest
from unittest.mock import patch
import source_screen_dev77 as s
import public_source_registry_dev77 as r
from b_runner_dev01 import strict_json
class TestDev77(unittest.TestCase):
 def setUp(self):
    self.prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
    self.c=dict(root='new-test-root',aliases=[],source_urls=[],source_text='independent candidate',template_ids=['fresh-template'],template_skeleton='fresh skeleton',lineage_reviewed=True)
 def test_immutable_prior_and_registry(self):
    d=r.build();self.assertEqual(d,strict_json(r.OUT.read_bytes()))
    self.assertEqual(d['prior_rows'],strict_json(r.PRIOR.read_bytes())['rows'])
    self.assertEqual(d['counts'],dict(prior_roots=21,added_roots=3,total_known_roots=24,added_source_snapshots=4,scientific_admission=0))
    self.assertFalse(d['independence_verified']);self.assertFalse(d['legal_clearance'])
    self.assertEqual(len(d['added_rows'][-1]['source_snapshots']),2)
 def test_known_wrapped_prompts_and_summaries(self):
    for mod in (s.a17,s.a18,s.a19,s.b76):
        rows=mod.load()[0]
        for row in (rows[0],rows[-1]):
            text='prefix '+row['payload']['messages'][0]['content']+' suffix'
            z=s.add_reservations(dict(self.c,source_text=text),self.prior)
            self.assertIn(mod.ROOT,z['direct_collisions']);self.assertTrue(z['excluded'])
    _,a19=s.verify_receipts()
    for c in (s.candidate17(),s.candidate18(),a19['candidate']):
        z=s.add_reservations(dict(self.c,template_skeleton='prefix '+c['source_text']+' suffix'),self.prior)
        self.assertIn(c['root'],z['direct_collisions'])
 def test_source_hashes_and_direct_precedence(self):
    d=s.verify_deltas()
    for root,h in [(s.a17.ROOT,s.a17.RAW_SHA),(s.a18.ROOT,s.a18.RAW_SHA),*((s.a19.ROOT,h) for h in d['A019']['source_snapshot_sha256s'])]:
        prior=dict(self.prior,excluded=True,linked_collisions=[root,'unrelated-linked'])
        z=s.add_reservations(dict(self.c,source_snapshot_sha256=h.upper()),prior)
        self.assertEqual(z['direct_collisions'],[root]);self.assertEqual(z['linked_collisions'],['unrelated-linked'])
        self.assertFalse(z['admitted']);self.assertFalse(z['independence_verified'])
 def test_predecessor_delegation_and_no_false_admission(self):
    with patch('b_minimum_gate_14b_dev75_plan.screen',return_value=self.prior) as prior:
        self.assertEqual(s.screen(self.c),self.prior);prior.assert_called_once_with(self.c)
    self.assertEqual(s.add_reservations(self.c,self.prior),self.prior)
 def test_missing_lineage_rejects(self):
    with self.assertRaises(ValueError):s.add_reservations(dict(self.c,lineage_reviewed=False),self.prior)
if __name__=='__main__':unittest.main()
