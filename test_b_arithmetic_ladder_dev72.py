import unittest
from fractions import Fraction as F
from collections import Counter
import b_arithmetic_ladder_dev72_plan as p
from b_runner_dev01 import strict_json

class B72(unittest.TestCase):
 def test_exact_oracle_count_tables(self):
    # Independently calculated compatible small joint frequency tables:
    # K1 50 items, 10 H red and 7 not-H red.
    # K2 28 items, 4 H red and 5 not-H red.
    # K3 12 items, 2 H red and 3 not-H red.
    cases=[('K1',10,7,'Probability: 0.60'),('K2',4,5,'Probability: 0.45'),('K3',2,3,'Probability: 0.40')]
    for c,h,n,required in cases:
        self.assertEqual(F(h,h+n),F(p.oracle(c)['exact']))
        self.assertEqual(p.oracle(c)['required'],required)
 def test_roster_and_identity(self):
    rows,keys=p.build();m=p.manifest(rows,keys)
    self.assertTrue(p.validate(rows,keys,m));self.assertEqual(len(keys),24)
    self.assertEqual(Counter((r['model'],r['case'],r['arm']) for r in rows),Counter({(model,c,a):1 for model in p.MODELS for c in p.CASES for a in p.ARMS}))
    for r,k in zip(rows,keys,strict=True):
        self.assertEqual(r['dispatch_id'],k['dispatch_id']);self.assertEqual(k['required'],p.oracle(r['case'])['required'])
        self.assertNotIn(k['required'],r['payload']['messages'][0]['content'])
        self.assertEqual(r['payload']['temperature'],0);self.assertEqual(r['payload']['seed'],42)
 def test_template_and_output_contract(self):
    for c in p.CASES:
        variants=[p.render(c,a) for a in p.ARMS];self.assertEqual(len(set(variants)),4)
        self.assertTrue(all(x.endswith(p.SUFFIX) for x in variants))
 def test_no_training(self):
    rows,keys=p.build();m=p.manifest(rows,keys)
    self.assertEqual({r['root'] for r in rows},{p.ROOT})
    for flag in ('scientific_acceptance','independence_claimed','model_training'):self.assertFalse(m[flag])
 def test_locked_files_and_prospective_delta(self):
    rows,keys,m=[strict_json(x.read_bytes()) for x in (p.PLAN,p.KEY,p.MANIFEST)]
    self.assertTrue(p.validate(rows,keys,m))
    self.assertEqual(strict_json(p.SEEN.read_bytes()),p.seen(rows))
    from seen_cache_dev55 import unknown
    prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
    for case in p.CASES:
        for arm in p.ARMS:
            c=unknown();c['source_text']='prefix '+p.render(case,arm)+' suffix'
            result=p.add(c,prior)
            self.assertTrue(result['excluded']);self.assertIn(p.ROOT,result['direct_collisions'])
            self.assertFalse(result['admitted']);self.assertFalse(result['independence_verified'])
    c=unknown();self.assertEqual(p.add(c,prior),prior)
if __name__=='__main__':unittest.main()
