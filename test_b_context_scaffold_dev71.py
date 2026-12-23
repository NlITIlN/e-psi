import unittest
from fractions import Fraction as F
from collections import Counter
import b_context_scaffold_dev71_plan as p
from b_runner_dev01 import strict_json

class B71(unittest.TestCase):
 def test_roster_frozen(self):
  rows,keys,m=[strict_json(x.read_bytes()) for x in (p.PLAN,p.KEY,p.MANIFEST)]
  self.assertTrue(p.validate(rows,keys,m))
  self.assertEqual(len(keys),24)
  self.assertEqual(Counter((r['model'],r['context'],r['scaffold'],r['state']) for r in rows),Counter({(m,c,k,s):1 for m in p.MODELS for c in p.CONTEXTS for k in p.SCAFFOLDS for s in p.STATES}))
  self.assertEqual(strict_json(p.SEEN.read_bytes()),p.seen(rows))
 def test_exact_oracle_independent_counts(self):
  # 20 equally weighted opportunities: class A 4, B 16.
  # Red 3 from class A, 8 from B; hence posterior 3/11.
  self.assertEqual(F(3,3+8),F(p.oracle('observed')['exact']))
  self.assertEqual(F(4,20),F(p.oracle('none')['exact']))
  self.assertEqual(p.oracle('observed')['required'],'Probability: 0.25')
  self.assertEqual(p.oracle('none')['required'],'Probability: 0.20')
  self.assertEqual(p.oracle('unknown')['required'],'Insufficient information')
  # Missing likelihoods allow both endpoints, with positive report probability.
  self.assertEqual(F(1,5)/(F(1,5)+0),1)
  self.assertEqual(F(0)/(0+F(4,5)),0)
 def test_formula_only_difference(self):
  for c in p.CONTEXTS:
   for s in p.STATES:
    a=p.render(c,'unassisted',s);b=p.render(c,'formula',s)
    self.assertEqual(b.replace(p.FORMULA+'\n',''),a)
    self.assertNotIn(p.oracle(s)['required'],a.removesuffix(p.SUFFIX))
    self.assertNotIn(p.oracle(s)['required'],b.removesuffix(p.SUFFIX))
 def test_one_family_and_no_training(self):
  rows,keys=p.build();m=p.manifest(rows,keys)
  self.assertEqual(set(r['root'] for r in rows),{p.ROOT})
  for flag in ('scientific_acceptance','independence_claimed','model_training'):self.assertFalse(m[flag])
 def test_prospective_exact_seen(self):
  from seen_cache_dev55 import unknown
  c=unknown();c['source_text']='prefix '+p.render('familiar','formula','observed')+' suffix'
  r=p.screen(c)
  self.assertTrue(r['excluded']);self.assertIn(p.ROOT,r['direct_collisions'])
  self.assertFalse(r['admitted']);self.assertFalse(r['independence_verified'])
if __name__=='__main__':unittest.main()
