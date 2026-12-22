import unittest
from a010_local_plan import load,cases,prompt
class A010PlanTests(unittest.TestCase):
    def test_roster_and_no_role_assignment(self):
        p,k,m=load();self.assertEqual(len(p),12);self.assertEqual(len(k),6)
        self.assertEqual(len({r['root'] for r in p}),2)
        self.assertFalse(m['model_training']);self.assertFalse(m['scientific_acceptance'])
    def test_generation_only(self):
        p,k,m=load();c,_=cases()
        for r in p:
            x=c[r['label']]
            txt=r['payload']['messages'][0]['content']
            self.assertEqual(txt,prompt(x))
            self.assertNotIn('dispatch_id',txt)
            for slot in x['slots']:
                self.assertNotIn(slot,txt)
        self.assertEqual({r['payload']['max_tokens'] for r in p},{384})
if __name__=="__main__":unittest.main()
