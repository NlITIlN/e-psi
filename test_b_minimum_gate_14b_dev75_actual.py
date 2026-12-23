"""Replay the actual Dev75 archive independently of the local run directory."""
import unittest
from fractions import Fraction as F
import b_minimum_gate_14b_dev75_plan as p
from b_minimum_gate_14b_dev75_receipt import OUT,projection,unwire,summarize
from b_runner_dev01 import BASE,sha,strict_json,from_http
PIN='fb6ad85645d0dc7565167baf331acbf6f69a3213b6109b854965f50b948a4faf'
class Dev75Actual(unittest.TestCase):
    def setUp(self):
        raw=OUT.read_bytes();self.assertEqual(sha(raw),PIN)
        self.d=strict_json(raw);self.rows,self.keys=p.build()
        self.assertEqual(self.d['manifest_sha256'],sha(p.MANIFEST.read_bytes()))
        self.assertEqual(self.d['runner_sha256'],sha((BASE/'run_b_minimum_gate_14b_dev75_windows.py').read_bytes()))
    def test_wire_replay_and_combined_verdict(self):
        self.assertEqual(len(self.d['runs']),1)
        run=self.d['runs'][0];meta=run['metadata'];report=run['report']
        self.assertEqual(meta['model_sha256'],p.ARTIFACTS['14b']['sha256'])
        self.assertEqual(meta['grammar'],p.GRAMMAR)
        self.assertEqual(meta['runtime_sha256'],p.RUNTIME['binary_sha256'])
        self.assertEqual(meta['fixture_sha256'],sha(p.PLAN.read_bytes()))
        self.assertEqual(meta['runner_sha256'],self.d['runner_sha256'])
        self.assertFalse(meta['acceptance_claimed'])
        self.assertEqual((report['planned'],report['observed']),(24,24))
        self.assertFalse(report['technical_stop']);self.assertFalse(report['resource_guard']);self.assertIsNone(report['error'])
        self.assertGreaterEqual(report['min_host_bytes'],p.GUARDS['host_cutoff_bytes'])
        self.assertGreaterEqual(report['min_gpu_mib'],p.GUARDS['gpu_cutoff_mib'])
        self.assertLess(report['max_gpu_temperature_c'],p.GUARDS['temperature_cutoff_c'])
        self.assertEqual(len(run['rows']),24);self.assertEqual(report['not_observed'],[])
        seen={}
        for q,z,o in zip(projection(self.rows,'14b'),run['rows'],report['rows'],strict=True):
            i=q['dispatch_id'];self.assertEqual((z['dispatch_id'],o['dispatch_id']),(i,i));self.assertEqual(z['record'],o)
            self.assertFalse(o['details']['technical_flags'])
            b=unwire(z['wire']);msg=strict_json(b)['choices'][0]['message']
            self.assertFalse(msg.get('reasoning_content'))
            a=from_http(dict(case_id=i,payload=q['payload']),b)
            self.assertEqual(a['text'],o['raw_text']);self.assertEqual(a['status'],'ok')
            seen[i]=a
        result=summarize(self.rows,self.keys,seen)
        parent=p.prior()['actual']['summary'];combined={**parent['verdicts'],**result['verdicts']}
        result.update(combined_verdicts=combined,comparison_complete=True,smallest_observed_passing=None)
        self.assertEqual(result,self.d['summary'])
        self.assertTrue(all(x['operational_pass'] is False for x in combined.values()))
        self.assertFalse(self.d['scientific_acceptance']);self.assertFalse(self.d['independence_claimed']);self.assertFalse(self.d['model_training'])
    def test_exact_bayes_witnesses_and_errors(self):
        # Integer counts of H-and-E and not-H-and-E are proportional to the supplied probabilities.
        expected={'C5':F(6,12),'C6':F(3,10),'C7':F(6,20),'C8':F(3,15)}
        keys={r['item']:k for r,k in zip(self.rows,self.keys,strict=True)}
        for ident,target in expected.items():self.assertEqual(F(keys[ident]['exact']),target)
        errors={x['item']:F(x['value']) for x in self.d['summary']['rows'] if not x['required_match']}
        self.assertEqual(errors,{'C5':F(9,20),'C6':F(1,4),'C7':F(3,5),'C8':F(1,10)})
        v=self.d['summary']['verdicts']['14b']
        self.assertEqual((v['qualified'],v['strict'],v['mode'],v['unknown_strict']),(24,20,24,4))
        self.assertEqual([v['domains'][g]['strict_match'] for g in p.DOMAINS],[8,4,8])
        self.assertEqual(v['conditional_numeric_mae_exact'],'1/40')
        self.assertFalse(v['operational_pass'])
