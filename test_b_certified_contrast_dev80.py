import unittest
from fractions import Fraction as F
import b_certified_contrast_dev80 as p
from b_runner_dev01 import sha,strict_json
class TestDev80(unittest.TestCase):
 def test_typed_missing_boundary_invalid_unknown(self):
    row=lambda kind,value:dict(kind=kind,value=value)
    values={'b':row('observed_grid','1'),'m':row('not_observed',None),'i':row('invalid',None),'u':row('unidentified',None),'o':row('observed_grid','1/13')}
    r=p.evaluate(values,{k:1 for k in ('b','m','i','u','o','absent')},None)
    self.assertEqual(r['blockers'],{'b':'boundary','m':'not_observed','i':'invalid','u':'unidentified','o':'off_grid','absent':'not_observed'})
    self.assertTrue(r['target_unidentified'])
    self.assertIsNone(r['closed_contains']);self.assertIsNone(r['point_abs_gt_threshold'])
    r=p.evaluate(values,{k:0 for k in values},[])
    self.assertEqual(r['status'],'calculable');self.assertTrue(r['attainable_contains'])
    r=p.evaluate({}, {}, None);self.assertEqual(r['status'],'unresolved')
    for bad in (.5,True,'0.5e0','1/0'):
        with self.assertRaises(ValueError):p.evaluate({'x':row('observed_grid',bad)},{'x':1},[])
    with self.assertRaises(ValueError):p.evaluate({'x':row('not_observed','0')},{'x':1},[])
    with self.assertRaises(ValueError):p.evaluate({}, {'missing':'1/100003'},[])
    with self.assertRaises(ValueError):p.exact(F(2**129))
    with self.assertRaises(ValueError):p.evaluate({}, {str(i):1024 for i in range(5)},[])
 def test_closed_not_attained_and_threshold(self):
    r=p.evaluate({'x':{'kind':'observed_grid','value':'3/20'},'y':{'kind':'observed_grid','value':'1/10'}},{'x':1,'y':-1},[],point_threshold='0',halfwidth_threshold='1/100')
    self.assertEqual(r['status'],'calculable')
    self.assertTrue(r['closed_contains']);self.assertFalse(r['attainable_contains']);self.assertTrue(r['closure_only'])
    self.assertEqual(r['bounds']['low'],['0','0']);self.assertTrue(r['point_abs_gt_threshold']);self.assertFalse(r['halfwidth_le_threshold'])
    # An exactly supplied rational threshold strictly between computed endpoints leaves a decision unresolved.
    obs={'x':{'kind':'observed_grid','value':'3/5'}}
    b=p.evaluate(obs,{'x':1},[])['bounds']['point'];lo,hi=map(F,b)
    self.assertLess(lo,hi)
    # Compare primitive directly: wrapper deliberately limits input bit lengths.
    self.assertIsNone(p.compare_gt((lo,hi),(lo+hi)/2))
 def test_actual_midpoint(self):
    d=p.strict_json(p.OUT.read_bytes())['midpoint']
    self.assertEqual(d['exact_posterior'],['33/61','7/40'])
    self.assertEqual(d['exact_grid'],{'T+':'11/20','T-':'1/5','C':'7/20'})
    self.assertEqual(d['actual_legacy_grid'],{'T+':'11/20','T-':'3/20','C':'7/20'})
    self.assertTrue(d['certified_safe']);self.assertFalse(d['legacy_safe']);self.assertTrue(d['legacy_flip_confirmed'])
    self.assertLess(F(d['certified_metrics']['bT_halfwidth'][1]),F(1,4))
    self.assertGreater(F(d['wrong_neighbor_bT_bounds']['halfwidth'][0]),F(1,4))
 def test_prior_receipts_and_portable_replay(self):
    raw=p.OUT.read_bytes();self.assertEqual(sha(raw),'d8872c7605105231c078c7958b09b0d83767bf6a5dc5adad0604fd69fc56a9b2')
    d=strict_json(raw)
    self.assertEqual(d['historical'],p.historical_replay())
    self.assertEqual(d['historical']['counts'],dict(planned=308,calculable=268,closure_contains=62,exact_contains=55,closure_only=7,float_closure_mismatch=3,numeric_coordinate_comparisons=1072,unresolved=40))
    self.assertLess(F(d['historical']['max_legacy_distance_from_certified_interval']),F(1,10**12))
    self.assertFalse(d['scientific_acceptance'])
if __name__=='__main__':unittest.main()
