import unittest
from b_runner_dev01 import MODELS
import b_context_scaffold_dev71_plan as p
from b_context_scaffold_dev71_receipt import summarize

class TestReceipt(unittest.TestCase):
 def setUp(self):
  self.r,self.k=p.build()
 def test_all_correct(self):
  obs={x['dispatch_id']:dict(status='ok',text=x['required']) for x in self.k}
  s=summarize(self.r,self.k,obs)
  self.assertEqual(len(s['rows']),24); self.assertEqual(len(s['groups']),8)
  self.assertTrue(all(g['strict_match']==g['qualified']==g['planned']==3 for g in s['groups'].values()))
  self.assertTrue(all(x['strict_delta']==0 for x in s['pairs']))
 def test_missing_not_zero(self):
  s=summarize(self.r,self.k,{})
  self.assertTrue(all(x['strict_delta'] is None for x in s['pairs']))
  self.assertTrue(all(g['unresolved']==g['planned']==3 and g['observed']==0 for g in s['groups'].values()))
 def test_one_factor_delta(self):
  obs={k['dispatch_id']:dict(status='ok',text=k['required'] if r['scaffold']=='formula' else 'Probability: 0.00') for r,k in zip(self.r,self.k,strict=True)}
  s=summarize(self.r,self.k,obs)
  self.assertTrue(all(x['strict_delta']==1 for x in s['pairs'] if x['factor']=='scaffold'))
  self.assertTrue(all(x['strict_delta']==0 for x in s['pairs'] if x['factor']=='context'))
  self.assertTrue(all(x['grid_delta'] is None for x in s['pairs'] if x['state']=='unknown'))
 def test_malformed_and_technical(self):
  a,b=self.k[:2]
  obs={a['dispatch_id']:dict(status='technical_error',text=a['required']),b['dispatch_id']:dict(status='ok',text='bad')}
  s=summarize(self.r,self.k,obs);y={r['dispatch_id']:r for r in s['rows']}
  self.assertIsNone(y[a['dispatch_id']]['required_match']);self.assertIsNone(y[b['dispatch_id']]['required_match'])
  self.assertEqual(y[b['dispatch_id']]['status'],'format_error')
if __name__=='__main__':unittest.main()
