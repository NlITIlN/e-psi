import unittest
from fractions import Fraction as F
from collections import Counter
import b_state_fallback_dev73_plan as p
from b_runner_dev01 import strict_json
class TestB73(unittest.TestCase):
 def test_counts_and_unknown(self):
    # Independent joint counts: 50 items, 20 H, 30 not H, 6 red H, 24 red not H.
    self.assertEqual(F(20,50),F(p.oracle('none')['exact']))
    self.assertEqual(F(6,30),F(p.oracle('observed')['exact']))
    self.assertEqual(p.oracle('none')['required'],'Probability: 0.40')
    self.assertEqual(p.oracle('observed')['required'],'Probability: 0.20')
    self.assertEqual(p.oracle('unknown')['required'],'Insufficient information')
    self.assertEqual(F(0)/(0+F(3,5)),0);self.assertEqual(F(2,5)/(F(2,5)+0),1)
 def test_only_adjacent_clause_added(self):
    for c in p.CASES:
        variants=[p.render(c,a) for a in p.ARMS]
        for old,new,clause in zip(variants[:-1],variants[1:],[p.FORMULA,p.PRIOR,p.UNKNOWN],strict=True):
            self.assertEqual(new.replace(clause+'\n',''),old)
        self.assertTrue(all(v.endswith(p.SUFFIX) for v in variants))
        self.assertTrue(all('Probability: 0.20' not in v and 'Probability: 0.40' not in v for v in variants))
 def test_roster_and_identity(self):
    rows,keys=p.build();m=p.manifest(rows,keys);self.assertTrue(p.validate(rows,keys,m))
    self.assertEqual(len(keys),24);self.assertEqual(Counter((r['model'],r['case'],r['arm']) for r in rows),Counter({(model,c,a):1 for model in p.MODELS for c in p.CASES for a in p.ARMS}))
    for r,k in zip(rows,keys,strict=True):
        self.assertEqual(r['dispatch_id'],k['dispatch_id']);self.assertEqual(k['required'],p.oracle(r['case'])['required']);self.assertEqual(r['payload']['temperature'],0);self.assertEqual(r['payload']['seed'],42)
    self.assertEqual({r['root'] for r in rows},{p.ROOT})
    for flag in ('scientific_acceptance','independence_claimed','model_training'):self.assertFalse(m[flag])
 def test_frozen_and_seen_delta(self):
    rows,keys,m=[strict_json(x.read_bytes()) for x in (p.PLAN,p.KEY,p.MANIFEST)]
    self.assertTrue(p.validate(rows,keys,m));self.assertEqual(strict_json(p.SEEN.read_bytes()),p.seen(rows))
    from seen_cache_dev55 import unknown
    prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
    for case in p.CASES:
        for arm in p.ARMS:
            c=unknown();c['source_text']='prefix '+p.render(case,arm)+' suffix'
            result=p.add(c,prior);self.assertTrue(result['excluded']);self.assertIn(p.ROOT,result['direct_collisions']);self.assertFalse(result['admitted']);self.assertFalse(result['independence_verified'])
    self.assertEqual(p.add(unknown(),prior),prior)
if __name__=='__main__':unittest.main()
