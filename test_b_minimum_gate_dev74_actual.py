import unittest,re
from fractions import Fraction as F
from collections import Counter
from b_minimum_gate_dev74_receipt import *
class TestActualB74(unittest.TestCase):
 def test_actual_raw_replay(self):
    raw=OUT.read_bytes();self.assertEqual(sha(raw),'3038235181a1fce6c52696a51de6b3e306bac20af56e98b3225c9d065eb3eb4f')
    d=strict_json(raw);rows,keys,m=[read(x) for x in (p.PLAN,p.KEY,p.MANIFEST)]
    self.assertTrue(p.validate(rows,keys,m));self.assertEqual(d['manifest_sha256'],sha(p.MANIFEST.read_bytes()))
    self.assertEqual(d['runner_sha256'],sha((BASE/'run_b_minimum_gate_dev74_windows.py').read_bytes()))
    obs={};reference={x['dispatch_id']:x['required'] for x in keys};independent=Counter()
    for run in d['runs']:
        plan=projection(rows,run['model']);report=run['report'];self.assertEqual(report['observed'],24);self.assertEqual(report['planned'],24)
        self.assertFalse(report['technical_stop']);self.assertFalse(report['resource_guard']);self.assertIsNone(report['error']);self.assertGreaterEqual(report['min_host_bytes'],p.GUARDS['host_cutoff_bytes']);self.assertGreaterEqual(report['min_gpu_mib'],p.GUARDS['gpu_cutoff_mib']);self.assertLess(report['max_gpu_temperature_c'],p.GUARDS['temperature_cutoff_c'])
        self.assertEqual(len(run['rows']),24);self.assertEqual(run['metadata']['model_sha256'],p.ARTIFACTS[run['model']]['sha256']);self.assertEqual(run['metadata']['runtime_sha256'],p.RUNTIME['binary_sha256'])
        for q,c in zip(plan,run['rows'],strict=True):
            i=q['dispatch_id'];self.assertEqual(i,c['dispatch_id']);self.assertEqual(c['record']['details']['technical_flags'],[])
            wire=unwire(c['wire']);v=from_http(dict(case_id=i,payload=q['payload']),wire)
            self.assertEqual(v['status'],'ok');self.assertEqual(v['text'],c['record']['raw_text']);obs[i]=v
            # Independent strict count directly from raw content vs original key.
            msg=strict_json(wire)['choices'][0]['message']['content'];self.assertEqual(msg,v['text'])
            row=next(x for x in rows if x['dispatch_id']==i)
            body=re.sub(r'^\s*<think>\s*</think>\s*','',msg,count=1).strip()
            self.assertNotIn('<think>',body);self.assertNotIn('</think>',body);independent[row['model'],row['domain']]+=int(body==reference[i])
    s=summarize(rows,keys,obs);self.assertEqual(s,d['summary']);self.assertTrue(s['comparison_complete']);self.assertIsNone(s['smallest_observed_passing'])
    expected={'1.7b':(8,[4,0,4],14),'4b':(18,[6,4,8],24),'8b':(20,[7,5,8],24)}
    for tag,(total,domains,mode) in expected.items():
        v=s['verdicts'][tag];self.assertEqual(v['strict'],total);self.assertEqual(v['mode'],mode);self.assertEqual(v['unknown_strict'],4);self.assertFalse(v['operational_pass']);self.assertEqual([independent[tag,dom] for dom in p.DOMAINS],domains)
        self.assertEqual([v['domains'][dom]['strict_match'] for dom in p.DOMAINS],domains)
    self.assertEqual(len(obs),72);self.assertFalse(d['scientific_acceptance']);self.assertFalse(d['independence_claimed']);self.assertFalse(d['model_training'])
if __name__=='__main__':unittest.main()
