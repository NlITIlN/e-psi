import unittest
import b_state_fallback_dev73_plan as p
from b_state_fallback_dev73_receipt import summarize
class Receipt(unittest.TestCase):
 def setUp(self):self.rows,self.keys=p.build()
 def test_all_correct(self):
  obs={x['dispatch_id']:dict(status='ok',text=x['required']) for x in self.keys}
  s=summarize(self.rows,self.keys,obs);self.assertEqual(len(s['rows']),24);self.assertEqual(len(s['groups']),8);self.assertEqual(len(s['pairs']),18)
  self.assertTrue(all(g['strict_match']==g['qualified']==g['planned']==3 for g in s['groups'].values()))
  self.assertTrue(all(x['strict_delta']==0 for x in s['pairs']))
 def test_missing(self):
  s=summarize(self.rows,self.keys,{})
  self.assertTrue(all(x['strict_delta'] is None for x in s['pairs']))
  self.assertTrue(all(g['unresolved']==3 and g['observed']==0 for g in s['groups'].values()))
 def test_one_step(self):
  obs={k['dispatch_id']:dict(status='ok',text=k['required'] if r['arm']=='bare' else 'Insufficient information') for r,k in zip(self.rows,self.keys,strict=True)}
  s=summarize(self.rows,self.keys,obs)
  self.assertTrue(all(x['strict_delta']==(-1 if x['from_arm']=='bare' and x['case']!='unknown' else 0) for x in s['pairs']))
  self.assertTrue(all(x['grid_delta'] is None for x in s['pairs']))
 def test_technical(self):
  a,b=self.keys[:2];obs={a['dispatch_id']:dict(status='technical_error',text=a['required']),b['dispatch_id']:dict(status='ok',text='bad')}
  s=summarize(self.rows,self.keys,obs);d={r['dispatch_id']:r for r in s['rows']}
  self.assertIsNone(d[a['dispatch_id']]['required_match']);self.assertIsNone(d[b['dispatch_id']]['required_match']);self.assertEqual(d[b['dispatch_id']]['status'],'format_error')
if __name__=='__main__':unittest.main()
