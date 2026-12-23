import copy,unittest
import full_solver_seen_dev69 as p
from seen_cache_dev55 import unknown
OLD=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
class TestDev69(unittest.TestCase):
 def test_locked_roster(self):
  self.assertEqual(p.sha(p.OUT.read_bytes()),'0fe9a23408914ea63c2094840d8eda7ea7d866fa5f2dd52d88a3124247e03928');d=p.verify();self.assertEqual(len(d['entries']),32);self.assertEqual(len(d['aliases']),10)
 def test_32_exact_and_wrapped(self):
  _,known=p.material()
  for name,_,s in known:
   for field in ('source_text','template_skeleton'):
    c=unknown();c[field]='prefix '+s+' suffix';r,m=p.add(c,OLD);self.assertTrue(r['excluded'],name);self.assertIn(name,m);self.assertEqual(r['direct_collisions'],[p.ROOT]);self.assertFalse(r['admitted'])
 def test_root_alias_template(self):
  for k,v in [('root',p.ROOT),('aliases',[p.IDS[0]]),('template_ids',['dev67_full_solver_packet_v1'])]:
   c=unknown();c[k]=v;r,_=p.add(c,OLD);self.assertTrue(r['excluded'])
 def test_unknown_partial(self):
  c=unknown();self.assertEqual(p.add(c,OLD)[0],OLD);c['source_text']='A randomly chosen lot was produced';self.assertEqual(p.add(c,OLD)[0],OLD)
 def test_prior_preserved(self):
  before=dict(OLD,excluded=True,direct_collisions=['other'],linked_collisions=['linked']);c=unknown();c['root']=p.ROOT;r,_=p.add(c,before);self.assertEqual(r['direct_collisions'],[p.ROOT,'other']);self.assertEqual(r['linked_collisions'],['linked']);self.assertFalse(r['admitted'])
 def test_lineage_fail(self):
  c=unknown();c['lineage_reviewed']=False
  with self.assertRaises(ValueError):p.add(c,OLD)
if __name__=='__main__':unittest.main()