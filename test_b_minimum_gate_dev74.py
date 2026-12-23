import unittest
from collections import Counter
from fractions import Fraction as F
import b_minimum_gate_dev74_plan as p
from b_runner_dev01 import strict_json
from b_minimum_gate_dev74_receipt import summarize
class TestGate(unittest.TestCase):
 def setUp(self):self.rows,self.keys=p.build()
 def test_locked_roster_and_match(self):
    m=p.manifest(self.rows,self.keys);self.assertTrue(p.validate(self.rows,self.keys,m));self.assertEqual(len(self.rows),72)
    self.assertEqual(Counter((r['model'],r['domain']) for r in self.rows),Counter({(m,d):8 for m in p.MODELS for d in p.DOMAINS}))
    prompt_lists=[[r['payload']['messages'] for r in self.rows if r['model']==tag] for tag in p.MODELS];self.assertTrue(all(x==prompt_lists[0] for x in prompt_lists))
    rows,keys,m=[strict_json(x.read_bytes()) for x in (p.PLAN,p.KEY,p.MANIFEST)];self.assertTrue(p.validate(rows,keys,m));self.assertEqual(strict_json(p.SEEN.read_bytes()),p.seen(rows))
    self.assertTrue(all(r['payload']['temperature']==0 and r['payload']['seed']==42 and r['payload']['cache_prompt'] is False for r in rows))
 def test_oracle_independent_table(self):
    # Separate integer ratios and manually verified twentieths (none is missing likelihoods).
    twentieths=[11,13,6,3,7,9,6,10,7,12,5,14,10,6,6,4,8,11,5,13,None,None,None,None]
    for (item,domain,state,question,v),value in zip(p.cases(),twentieths,strict=True):
        self.assertEqual(v,None if value is None else F(value,20))
        self.assertEqual(p.oracle(v)['required'],'Insufficient information' if value is None else f'Probability: {value/20:.2f}')
    # For 4 source-table examples: selected-color numerator/denominator are (7,20), (12,20), (3,12), (14,20).
    # For 4 Bayes examples use a count table of 100 or 10 equally weighted items.
    self.assertEqual([F(24,48),F(15,50),F(24,80),F(6,30)],[p.cases()[i][-1] for i in range(12,16)])
 def verified(self):return {x['dispatch_id']:dict(status='ok',text=x['required']) for x in self.keys}
 def test_all_correct_and_no_science(self):
    v=summarize(self.rows,self.keys,self.verified());self.assertEqual(len(v['rows']),72);self.assertTrue(v['comparison_complete']);self.assertEqual(v['smallest_observed_passing'],'1.7b')
    for r in v['verdicts'].values():self.assertEqual(r['strict'],24);self.assertTrue(r['operational_pass']);self.assertFalse(r['scientific_admission'])
 def test_unknown_critical_and_domain_threshold(self):
    o=self.verified();one=next(r for r in self.rows if r['model']=='1.7b' and r['state']=='unknown');o[one['dispatch_id']]['text']='Probability: 0.20'
    wrong=[r for r in self.rows if r['model']=='4b' and r['domain']=='arithmetic'][:3]
    for r in wrong:o[r['dispatch_id']]['text']='Probability: 0.00'
    v=summarize(self.rows,self.keys,o);self.assertEqual(v['verdicts']['1.7b']['strict'],23);self.assertFalse(v['verdicts']['1.7b']['operational_pass']);self.assertEqual(v['verdicts']['4b']['strict'],21);self.assertFalse(v['verdicts']['4b']['operational_pass']);self.assertEqual(v['smallest_observed_passing'],'8b')
 def test_total_threshold_and_incomplete(self):
    o=self.verified()
    for domain in p.DOMAINS:
        wrong=[r for r in self.rows if r['model']=='1.7b' and r['domain']==domain and r['state']!='unknown'][:2]
        for r in wrong:o[r['dispatch_id']]['text']='Probability: 0.00'
    v=summarize(self.rows,self.keys,o);self.assertEqual(v['verdicts']['1.7b']['strict'],18);self.assertFalse(v['verdicts']['1.7b']['operational_pass'])
    r=next(r for r in self.rows if r['model']=='4b');o.pop(r['dispatch_id']);v=summarize(self.rows,self.keys,o);self.assertIsNone(v['verdicts']['4b']['operational_pass']);self.assertIsNone(v['smallest_observed_passing']);self.assertFalse(v['comparison_complete'])
 def test_seen_delta_and_resource_thresholds(self):
    from seen_cache_dev55 import unknown
    from run_b_minimum_gate_dev74_windows import preflight,safe,HOST_CUTOFF,HOST_PRELOAD,GPU_PRELOAD,GPU_CUTOFF,TEMP_CUTOFF
    c=unknown();pre=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
    for r in self.rows[:24]:
        c=unknown();c['source_text']='prefix '+r['payload']['messages'][0]['content']+' suffix';z=p.add(c,pre);self.assertTrue(z['excluded']);self.assertIn(p.ROOT,z['direct_collisions']);self.assertFalse(z['admitted'])
    self.assertEqual(p.add(unknown(),pre),pre)
    g=dict(free_mib=GPU_PRELOAD,temperature_c=60,utilization_percent=0);self.assertTrue(preflight(HOST_PRELOAD,g));self.assertFalse(preflight(HOST_PRELOAD-1,g));self.assertTrue(safe(HOST_CUTOFF,g));self.assertFalse(safe(HOST_CUTOFF-1,g));self.assertFalse(safe(HOST_CUTOFF,dict(g,free_mib=GPU_CUTOFF-1)));self.assertFalse(safe(HOST_CUTOFF,dict(g,temperature_c=TEMP_CUTOFF)))
if __name__=='__main__':unittest.main()
