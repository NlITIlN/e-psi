import unittest
from a017_nfirs_source_candidate import verify,candidate,block,RAW_SHA,ROOT
from a017_nfirs_local_plan import load,verify_math,cases,keys,MODELS
from eval_exclusion_reference import evaluate
class A017PlanTest(unittest.TestCase):
    def test_candidate(self):
        x=verify();self.assertEqual(x['source']['sha256'],RAW_SHA);self.assertEqual(x['prior_seen_check_status'],'pending_full_composite_before_dispatch');self.assertFalse(x['scientific_admission'])
    def test_math(self):self.assertTrue(verify_math())
    def test_roster(self):
        p,k,m=load();self.assertEqual(len(p),12);self.assertEqual(len(k),6);self.assertEqual(m['unique_slots_planned'],36)
        self.assertTrue(all(x['payload']['cache_prompt'] is False for x in p));self.assertFalse(m['external_review_authorized'])
    def test_qualifier_preserved(self):
        self.assertIn('nearly 1.1 million',candidate()['source_text'])
        self.assertIn('nearly 1.1 million',keys()['counts'][2])
    def test_self_exclusion(self):
        self.assertEqual(evaluate(candidate(),{'blocks':[block()]})['collisions'],[ROOT])
if __name__=='__main__':unittest.main()
