"""Recompute Dev69's observed augmentation against pinned historical worker results."""
import unittest
import full_solver_seen_dev69 as p
from seen_cache_dev55 import unknown
class TestActualDev69(unittest.TestCase):
 def test_actual(self):
  raw=(p.BASE/'evidence/v36_dev69_full_solver_seen_actual.json').read_bytes();self.assertEqual(p.sha(raw),'53916d8359aaef7d4348bce9590ebcf222da06626db3f0369db5cbabd2514c49');d=p.strict_json(raw);self.assertEqual(d['manifest_sha256'],p.sha(p.OUT.read_bytes()));self.assertTrue(d['unchanged']);self.assertEqual(d['before'],d['prior_worker']['before']);self.assertEqual(d['before'],d['prior_worker']['after']);_,k=p.material();c=unknown();c['source_text']='prefix '+k[0][2]+' suffix';e=unknown();e['source_text']=k[2][2];cases=[c,e,unknown()]
  self.assertEqual([x['result']['excluded'] for x in d['prior_worker']['results']],[False,False,False]);self.assertEqual([x['result']['excluded'] for x in d['new']],[True,True,False]);self.assertFalse(d['admitted']);self.assertFalse(d['independence_verified'])
  for candidate,old,new in zip(cases,d['prior_worker']['results'],d['new'],strict=True):
   r,m=p.add(candidate,old['result']);self.assertEqual(r,new['result']);self.assertEqual(m,new['matches'])
if __name__=='__main__':unittest.main()