import unittest
from b_grammar_order_dev46_plan import *
from b_report_identification_dev45_plan import GRAMMAR as OLD
class B46OrderTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
    def test_exact_frozen_plan(self):
        self.assertTrue(validate(self.p,self.k,self.m))
    def test_only_outer_alternative_order(self):
        numeric=OLD.removeprefix('root ::= ').removesuffix(' | "Insufficient information"')
        self.assertEqual(GRAMMAR,'root ::= "Insufficient information" | '+numeric)
        self.assertEqual(len([f'Probability: {i/20:.2f}' for i in range(21)]+['Insufficient information']),22)
    def test_unchanged_payload_and_order(self):
        p=strict_json(P45.read_bytes())
        self.assertEqual(len(p),len(self.p))
        for a,b in zip(p,self.p):
            self.assertEqual(a['dispatch_id'],b['baseline_dispatch_id'])
            self.assertEqual({k:v for k,v in a.items() if k!='dispatch_id'},{k:v for k,v in b.items() if k not in ('dispatch_id','baseline_dispatch_id')})
            self.assertNotEqual(a['dispatch_id'],b['dispatch_id'])
    def test_identical_key(self):
        for a,b in zip(strict_json(K45.read_bytes()),self.k):
            self.assertEqual({k:v for k,v in a.items() if k!='dispatch_id'},{k:v for k,v in b.items() if k!='dispatch_id'})
    def test_seen_no_new_prompt(self):
        self.assertEqual(self.m['new_prompt_sha256'],[])
        self.assertFalse(self.m['independence_claimed'])