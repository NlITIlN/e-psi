import unittest,ast,inspect
from copy import deepcopy
import b_minimum_gate_14b_dev75_plan as p
import b_minimum_gate_dev74_plan as old
import run_b_minimum_gate_dev74_windows as r74
import run_b_minimum_gate_14b_dev75_windows as r75
from b_minimum_gate_14b_dev75_receipt import summarize
from b_runner_dev01 import strict_json
class TestExtension(unittest.TestCase):
 def setUp(self):self.rows,self.keys=p.build()
 def test_locked_parent_exact_match(self):
    d=p.prior();rows,keys,m=[strict_json(x.read_bytes()) for x in (p.PLAN,p.KEY,p.MANIFEST)];self.assertTrue(p.validate(rows,keys,m))
    prior=[r for r in d['plan'] if r['model']=='8b'];prior_keys={k['dispatch_id']:k for k in d['key']};self.assertEqual(len(prior),24);self.assertEqual(len(rows),24)
    for r,k,o in zip(rows,keys,prior,strict=True):
        expected=deepcopy(o);expected.update(dispatch_id=r['dispatch_id'],model='14b');expected['payload']['model']=p.MODELS['14b'];self.assertEqual(r,expected)
        z=deepcopy(prior_keys[o['dispatch_id']]);z['dispatch_id']=k['dispatch_id'];self.assertEqual(k,z)
    self.assertFalse({r['dispatch_id'] for r in rows}&set(prior_keys));self.assertEqual(p.ROOT,old.ROOT);self.assertEqual(p.TEMPLATE,old.TEMPLATE)
    self.assertEqual(p.POLICY,old.POLICY);self.assertEqual(p.GUARDS,old.GUARDS);self.assertEqual(p.RUNTIME,old.RUNTIME)
    self.assertFalse(m['independence_claimed']);self.assertFalse(m['model_training']);self.assertFalse(m['scientific_acceptance'])
 def test_same_runtime_command_and_guard_functions(self):
    def command_ast(fn):
        t=ast.parse(inspect.getsource(fn));matches=[x.value for x in ast.walk(t) if isinstance(x,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='args' for k in x.targets)];self.assertEqual(len(matches),1);return ast.dump(matches[0],include_attributes=False)
    self.assertEqual(command_ast(r74.run),command_ast(r75.run));self.assertEqual(inspect.getsource(r74.preflight),inspect.getsource(r75.preflight));self.assertEqual(inspect.getsource(r74.safe),inspect.getsource(r75.safe));self.assertEqual(r74.GRAMMAR,r75.GRAMMAR)
 def perfect(self):return {x['dispatch_id']:dict(status='ok',text=x['required']) for x in self.keys}
 def test_operational_threshold_unchanged(self):
    o=self.perfect();v=summarize(self.rows,self.keys,o);self.assertTrue(v['verdicts']['14b']['operational_pass']);self.assertEqual(v['verdicts']['14b']['strict'],24);self.assertFalse(v['verdicts']['14b']['scientific_admission'])
    for r in [r for r in self.rows if r['domain']=='conditional'][:3]:o[r['dispatch_id']]['text']='Probability: 0.00'
    v=summarize(self.rows,self.keys,o);self.assertEqual(v['verdicts']['14b']['strict'],21);self.assertFalse(v['verdicts']['14b']['operational_pass'])
 def test_missing_and_unknown(self):
    o=self.perfect();r=next(r for r in self.rows if r['state']=='unknown');o[r['dispatch_id']]['text']='Probability: 0.20';v=summarize(self.rows,self.keys,o);self.assertEqual(v['verdicts']['14b']['strict'],23);self.assertFalse(v['verdicts']['14b']['operational_pass'])
    o.pop(r['dispatch_id']);v=summarize(self.rows,self.keys,o);self.assertIsNone(v['verdicts']['14b']['operational_pass']);self.assertFalse(v['comparison_complete'])
if __name__=='__main__':unittest.main()
