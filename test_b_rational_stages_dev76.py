import ast,inspect,unittest
from collections import Counter
from fractions import Fraction as F
import b_rational_stages_dev76_plan as p
import run_b_rational_stages_dev76_windows as run
import run_b_minimum_gate_14b_dev75_windows as old
class TestDev76(unittest.TestCase):
 def test_integer_witnesses(self):
    # Independent joint counts on integer cohorts; U 42, H 12, E among H 9, E among not H 5.
    # D 60, H 36, E among H 9, E among not H 16.
    for c,n,h,hu,hv,grid in [('U',42,12,9,5,F(13,20)),('D',60,36,9,16,F(7,20))]:
        a,b,d,q,u,v,s,r=p.parts(c)
        self.assertEqual((a,b,d),(F(h,n),F(hu,h),F(hv,n-h)))
        self.assertEqual((q,u,v,s,r),(F(n-h,n),F(hu,n),F(hv,n),F(hu+hv,n),F(hu,hu+hv)))
        self.assertEqual(p.grid(r),grid);self.assertNotEqual(r,grid)
        self.assertEqual(len({a,1-a,b,1-b,d,1-d}),6)
        self.assertNotIn(r,{a,1-a,b,1-b,d,1-d,u,v,s})
        self.assertNotEqual(s,a)
    self.assertGreater(p.parts('U')[-1],p.parts('U')[0]);self.assertLess(p.parts('D')[-1],p.parts('D')[0])
 def test_exact_roster(self):
    rows,keys,m,s=p.load();self.assertEqual(len(rows),30)
    self.assertEqual(Counter((r['case'],r['arm']) for r in rows),Counter({(c,a):1 for c in p.CASES for a in p.ARMS}))
    self.assertEqual(len({r['payload']['messages'][0]['content'] for r in rows}),30)
    for r,k in zip(rows,keys,strict=True):
        self.assertEqual(r['dispatch_id'],k['dispatch_id'])
        self.assertEqual(r['payload']['messages'],[{'role':'user','content':p.render(r['case'],r['arm'])[0]}])
        self.assertFalse(r['payload']['cache_prompt']);self.assertEqual(r['payload']['seed'],42)
        self.assertNotIn('exact',r['payload'])
    self.assertEqual(sum(k['exact'] is None for k in keys),2)
    for flag in ('actual_dispatch','scientific_acceptance','independence_claimed','model_training'):self.assertFalse(m[flag])
 def test_isolated_targets(self):
    for c in p.CASES:
        prior,a,b,q,u,v,s,r=p.parts(c)
        for arm,want in [('bind_a',a),('bind_b',b),('complement',q),('product_u',u),('product_v_oracle_q',v),('upstream_composed',v),('sum_oracle_masses',s),('division_oracle_total',r),('normalize_oracle_masses',r),('whole_expression',r),('context_exact',r),('context_none',prior),('context_unknown',None),('round_oracle',p.grid(r)),('context_round',p.grid(r))]:
            self.assertEqual(p.render(c,arm)[1],want)
        self.assertNotIn(str(r),p.render(c,'context_exact')[0])
        self.assertNotIn(str(p.grid(r)),p.render(c,'round_oracle')[0])
        self.assertIn('Both P(E|H) and P(E|not H) are unspecified.',p.render(c,'context_unknown')[0])
 def test_reservation(self):
    rows,keys,m,s=p.load()
    prior=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
    fresh=dict(root='new-test-root',aliases=[],source_urls=[],source_text='independent candidate',template_ids=['fresh-template'],template_skeleton='fresh skeleton',lineage_reviewed=True)
    for row in rows:
        self.assertEqual(p.add_reservation(dict(fresh,source_text='Context '+row['payload']['messages'][0]['content']+' Footer'),prior)['direct_collisions'],[p.ROOT])
    self.assertEqual(p.add_reservation(fresh,prior),prior)
 def test_unchanged_runtime_guard(self):
    def command(fn):
        t=ast.parse(inspect.getsource(fn))
        return ast.dump(next(n.value for n in ast.walk(t) if isinstance(n,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='args' for k in n.targets)),include_attributes=False)
    self.assertEqual(command(run.run),command(old.run))
    self.assertEqual(inspect.getsource(run.preflight),inspect.getsource(old.preflight))
    self.assertEqual(inspect.getsource(run.safe),inspect.getsource(old.safe))
    self.assertEqual(run.GRAMMAR,p.GRAMMAR)
    self.assertEqual(run.FIXTURE_SHA,p.load()[2]['plan_sha256'])
    self.assertEqual(len(run.make_plan('b76stage',p.MODELS['14b'])),30)
    run.self_test()
 def test_rounding_ties(self):
    self.assertEqual(p.grid(F(1,40)),0)
    self.assertEqual(p.grid(F(3,40)),F(1,10))
    self.assertEqual(p.grid(F(39,40)),1)
if __name__=='__main__':unittest.main()
