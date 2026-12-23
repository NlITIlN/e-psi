"""Independent exact arithmetic/replay of frozen Dev76 actual."""
import unittest
from fractions import Fraction as F
import b_rational_stages_dev76_plan as p
import b_rational_stages_dev76_receipt as t
from b_runner_dev01 import sha
PIN='1cfeaa459214977b6a0b2c75112a0366d06d9912c890b8832b7997bde5e209fa'
class TestDev76Actual(unittest.TestCase):
 def setUp(self):
    self.rows,self.keys,self.m,self.s=p.load()
    self.d=t.read(t.OUT)
 def test_receipt_pin_and_replay(self):
    self.assertEqual(sha(t.OUT.read_bytes()),PIN)
    self.assertEqual(self.d['manifest_sha256'],sha(p.path('manifest').read_bytes()))
    self.assertEqual(self.d['runner_sha256'],sha(t.RUNNER.read_bytes()))
    self.assertEqual(self.d['parent_actual_sha256'],p.PARENT_ACTUAL_SHA)
    result=t.validate_run(self.d['run'],self.rows,self.keys,self.m)
    self.assertEqual(result,self.d['summary'])
    self.assertTrue(result['run_completed'])
    self.assertEqual((result['planned'],result['observed'],result['qualified'],result['unresolved']),(30,30,30,0))
    self.assertIsNone(result['operational_gate'])
    self.assertFalse(result['scientific_acceptance'])
 def test_semantic_fraction_not_serialization(self):
    key={'exact':'3/5'}
    self.assertTrue(t.grade_one(dict(status='ok',text='Fraction: 6/10'),key)['strict_match'])
    self.assertFalse(t.grade_one(dict(status='ok',text='Fraction: 6/10'),key)['reduced'])
    self.assertTrue(t.grade_one(dict(status='ok',text='Fraction: 3/5'),key)['reduced'])
    self.assertFalse(t.grade_one(dict(status='ok',text='Fraction: 7/10'),key)['strict_match'])
    self.assertFalse(t.grade_one(dict(status='ok',text='Insufficient information'),key)['mode_match'])
    self.assertTrue(t.grade_one(dict(status='ok',text='Insufficient information'),{'exact':None})['strict_match'])
    self.assertFalse(t.grade_one(dict(status='ok',text='Fraction: 0/1'),{'exact':None})['mode_match'])
    for obs in (None,dict(status='technical_error',reason='cache',text='Fraction: 3/5'),dict(status='ok',text='Fraction: 3/0'),dict(status='ok',text='<think>hidden</think>Fraction: 3/5')):
        g=t.grade_one(obs,key);self.assertTrue(g['unresolved']);self.assertIsNone(g['strict_match'])
 def test_independent_count_witnesses_and_observed_contrasts(self):
    lookup={(r['case'],r['arm']):r for r in self.d['summary']['rows']}
    for case,n,h,hu,hv,rounded in [('U',42,12,9,5,F(13,20)),('D',60,36,9,16,F(7,20))]:
        target=F(hu,hu+hv);u=F(hu,n);v=F(hv,n)
        for arm,want in [('product_u',u),('product_v_oracle_q',v),('sum_oracle_masses',u+v),('division_oracle_total',target),('normalize_oracle_masses',target),('upstream_composed',v),('whole_expression',target),('context_exact',target),('context_round',rounded),('round_oracle',rounded),('context_none',F(h,n))]:
            self.assertEqual(F(lookup[case,arm]['expected']),want)
        for arm in ('product_u','product_v_oracle_q','division_oracle_total','context_none','context_unknown','complement'):
            self.assertTrue(lookup[case,arm]['strict_match'])
        for arm in ('normalize_oracle_masses','whole_expression','context_exact','context_round','round_oracle'):
            self.assertFalse(lookup[case,arm]['strict_match'])
    self.assertTrue(lookup['U','sum_oracle_masses']['strict_match'])
    self.assertFalse(lookup['D','sum_oracle_masses']['strict_match'])
    self.assertTrue(lookup['U','upstream_composed']['strict_match'])
    self.assertFalse(lookup['D','upstream_composed']['strict_match'])
    self.assertEqual((lookup['U','normalize_oracle_masses']['value'],lookup['D','normalize_oracle_masses']['value']),('9/23','9/29'))
    self.assertEqual((lookup['U','context_exact']['value'],lookup['D','context_exact']['value']),('12/17','3/5'))
    self.assertEqual((lookup['U','round_oracle']['value'],lookup['D','round_oracle']['value']),('7/10','1/2'))
    self.assertEqual(sum(r['strict_match'] is True for r in lookup.values()),17)
if __name__=='__main__':unittest.main()
