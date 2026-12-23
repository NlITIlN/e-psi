import unittest
from b_neutral_label_dev47_plan import *
class B47NeutralPlanTest(unittest.TestCase):
    def setUp(self):
        self.p,self.k,self.m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
    def test_locked(self):
        self.assertTrue(validate(self.p,self.k,self.m))
        self.assertEqual(strict_json(SEEN.read_bytes()),seen(self.p))
    def test_only_response_contract(self):
        for a,b in zip(strict_json(P45.read_bytes()),self.p):
            self.assertEqual(a['dispatch_id'],b['baseline_dispatch_id'])
            self.assertEqual({k:v for k,v in a.items() if k not in ('dispatch_id','payload')},{k:v for k,v in b.items() if k not in ('dispatch_id','baseline_dispatch_id','payload')})
            self.assertEqual({k:v for k,v in a['payload'].items() if k!='messages'},{k:v for k,v in b['payload'].items() if k!='messages'})
            self.assertEqual(a['payload']['messages'][0]['content'][:-len(SUFFIX)],b['payload']['messages'][0]['content'][:-len(NEW_SUFFIX)])
    def test_key_preserved(self):
        for a,b in zip(strict_json(K45.read_bytes()),self.k):
            self.assertEqual((a['exact'],a['grid']),(b['exact'],b['grid']))
            self.assertEqual(b['required'],'B' if a['exact'] is None else a['required'].replace('Probability: ','A: '))
    def test_grammar(self):
        self.assertEqual(GRAMMAR,'root ::= "A: " ("0." [0-9] [05] | "1.00") | "B"')
    def test_seen_no_new_family(self):
        s=seen(self.p);self.assertEqual(len(s['blocks']),1)
        self.assertEqual(s['blocks'][0]['root'],ROOT)
        self.assertEqual(s['known_roots'],56)