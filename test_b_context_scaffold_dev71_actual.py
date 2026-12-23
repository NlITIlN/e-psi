import unittest
from b_context_scaffold_dev71_receipt import *

class TestActualB71(unittest.TestCase):
 def test_actual_raw_replay(self):
  raw=OUT.read_bytes();self.assertEqual(sha(raw),'e48f7dfe2f97d257d1fde0b7d045492f974f2f6a07886e0d5ed4ea2656919a54')
  d=strict_json(raw);rows,keys,m=[read(x) for x in (p.PLAN,p.KEY,p.MANIFEST)]
  self.assertTrue(p.validate(rows,keys,m));self.assertEqual(d['manifest_sha256'],sha(p.MANIFEST.read_bytes()))
  self.assertEqual(d['runner_sha256'],sha((BASE/'run_b_context_scaffold_dev71_windows.py').read_bytes()))
  obs={}
  for run in d['runs']:
   plan=projection(rows,run['model']);report=run['report']
   self.assertEqual(report['observed'],12);self.assertEqual(report['planned'],12)
   self.assertFalse(report['technical_stop']);self.assertFalse(report['resource_guard']);self.assertGreater(report['min_host_bytes'],1024**3)
   self.assertEqual(len(run['rows']),12)
   for q,c in zip(plan,run['rows'],strict=True):
    self.assertEqual(q['dispatch_id'],c['dispatch_id']);self.assertEqual(c['record']['details']['technical_flags'],[])
    v=from_http(dict(case_id=q['dispatch_id'],payload=q['payload']),unwire(c['wire']))
    self.assertEqual(v['status'],'ok');self.assertEqual(v['text'],c['record']['raw_text'])
    obs[q['dispatch_id']]=v
  s=summarize(rows,keys,obs);self.assertEqual(s,d['summary'])
  for model,strict,mode in [('1.7b',5,8),('8b',4,9)]:
   r=[x for x in s['rows'] if x['model']==model]
   self.assertEqual(sum(x['required_match'] is True for x in r),strict)
   self.assertEqual(sum(x['identification_match'] is True for x in r),mode)
   unknown=[x for x in r if x['state']=='unknown']
   self.assertTrue(all(x['kind']=='abstain' for x in unknown if x['scaffold']=='unassisted'))
   self.assertTrue(all(x['value']=='1/5' and x['required_match'] is False for x in unknown if x['scaffold']=='formula'))
  self.assertFalse(d['scientific_acceptance']);self.assertFalse(d['independence_claimed']);self.assertFalse(d['model_training'])
if __name__=='__main__':unittest.main()
