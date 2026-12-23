import unittest
from fractions import Fraction as F
from b_state_fallback_dev73_receipt import *

class TestActualB73(unittest.TestCase):
 def test_actual_raw_replay(self):
    raw=OUT.read_bytes();self.assertEqual(sha(raw),'a913fe6cf3e9cc5b9fb883c1320951664a9b2baa240e2e3911b4aacc47306568')
    d=strict_json(raw);rows,keys,m=[read(x) for x in (p.PLAN,p.KEY,p.MANIFEST)]
    self.assertTrue(p.validate(rows,keys,m));self.assertEqual(d['manifest_sha256'],sha(p.MANIFEST.read_bytes()))
    self.assertEqual(d['runner_sha256'],sha((BASE/'run_b_state_fallback_dev73_windows.py').read_bytes()))
    obs={}
    for run in d['runs']:
        plan=projection(rows,run['model']);report=run['report']
        self.assertEqual(report['observed'],12);self.assertEqual(report['planned'],12)
        self.assertFalse(report['technical_stop']);self.assertFalse(report['resource_guard']);self.assertGreater(report['min_host_bytes'],1024**3)
        self.assertEqual(len(run['rows']),12)
        for q,c in zip(plan,run['rows'],strict=True):
            self.assertEqual(q['dispatch_id'],c['dispatch_id']);self.assertEqual(c['record']['details']['technical_flags'],[])
            v=from_http(dict(case_id=q['dispatch_id'],payload=q['payload']),unwire(c['wire']))
            self.assertEqual(v['status'],'ok');self.assertEqual(v['text'],c['record']['raw_text']);obs[q['dispatch_id']]=v
    s=summarize(rows,keys,obs);self.assertEqual(s,d['summary'])
    ref={'1.7b':[[8,8,None],[8,8,8],[8,8,8],[8,6,8]],'8b':[[8,5,None],[8,6,None],[8,6,8],[8,6,8]]}
    for tag,groups in ref.items():
        for arm,values in zip(p.ARMS,groups,strict=True):
            by={x['case']:x for x in s['rows'] if x['model']==tag and x['arm']==arm}
            self.assertEqual([F(by[k]['value']) if by[k]['value'] is not None else None for k in p.CASES],[F(v,20) if v is not None else None for v in values])
    self.assertEqual([sum(x['required_match'] is True for x in s['rows'] if x['model']==m) for m in p.MODELS],[5,6])
    self.assertEqual([sum(x['identification_match'] is True for x in s['rows'] if x['model']==m) for m in p.MODELS],[9,10])
    self.assertFalse(d['scientific_acceptance']);self.assertFalse(d['independence_claimed']);self.assertFalse(d['model_training'])
if __name__=='__main__':unittest.main()
