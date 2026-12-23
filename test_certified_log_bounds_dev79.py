import unittest
from fractions import Fraction as F
from b_runner_dev01 import sha,strict_json
from formal import reference_f7_log_bounds as p
class TestCertifiedLogBounds(unittest.TestCase):
 def test_positive_range_and_reciprocal(self):
    for x in (F(1),F(2),F(1,2),F(10),F(1,10),F(3,2),F(1,10000000),F(2)**100,F(2)**-100):
        iv=p.ln_bounds(x)
        self.assertTrue(p.decimal_check(x,iv))
        self.assertLessEqual(iv[0],iv[1])
        coarse=p.ln_bounds(x,4)
        self.assertLessEqual(coarse[0],iv[0])
        self.assertLessEqual(iv[1],coarse[1])
        inv=p.ln_bounds(1/x)
        self.assertLessEqual(max(iv[0],-inv[1]),min(iv[1],-inv[0]))
    self.assertEqual(p.ln_bounds(F(1)),(F(0),F(0)))
 def test_threshold_tristate(self):
    self.assertTrue(p.compare_le((F(1,5),F(1,4)),F(1,4)))
    self.assertFalse(p.compare_le((F(1,3),F(1,2)),F(1,4)))
    self.assertIsNone(p.compare_le((F(1,5),F(1,3)),F(1,4)))
    self.assertIsNone(p.compare_gt((F(1,5),F(1,3)),F(1,4)))
    self.assertEqual(p.abs_interval((F(-1,4),F(1,3))),(F(0),F(1,3)))
    self.assertEqual(p.abs_interval((F(-1,3),F(-1,4))),(F(1,4),F(1,3)))
 def test_reject_invalid(self):
    for x in (F(0),F(-1),0.5):
        with self.assertRaises(ValueError):p.ln_bounds(x)
    for n in (0,-1,1.5,True):
        with self.assertRaises(ValueError):p.ln_bounds(F(2),n)
    for p0 in (F(0),F(1),.6):
        with self.assertRaises(ValueError):p.safe(p0,F(4))
 def test_exact_t19_and_open_cell(self):
    coeff={'T+':F(1,2),'T-':F(1,2),'C':F(-1)}
    for q in (F(3,10),F(1,4)):
        z=p.contrast_bounds({'T+':F(17,20),'T-':q,'C':F(3,5)},coeff)
        self.assertTrue(z['closed_contains'] and z['attainable_contains'])
        self.assertTrue(p.compare_gt(p.abs_interval(z['point']),F(3,100)))
        self.assertTrue(p.compare_gt(z['halfwidth'],F(1,4)))
    v=p.contrast_bounds({'x':F(3,20),'y':F(1,10)},{'x':F(1),'y':F(-1)})
    self.assertTrue(v['closed_contains']);self.assertFalse(v['attainable_contains'])
    self.assertEqual(v['low'],(F(0),F(0)))
 def test_actual_numeric_digest_and_replay(self):
    raw=p.OUT.read_bytes();self.assertEqual(sha(raw),'7b7e9d6de4d1041276183d023b47a447dbe4d053e46788df8a3c470337fde658')
    d=strict_json(raw)
    self.assertEqual(d,p.run())
    self.assertEqual((d['safe_cases'],d['default_cases'],d['boundary_cases'],d['decimal_sanity_cases']),(266,18,69,259))
    self.assertEqual(len(d['grid_differences']),26)
    self.assertEqual(d['matched_grid_decision_differences'],[])
    self.assertEqual(d['unresolved_thresholds'],[])
    self.assertEqual(sum(x['certified_safe'] for x in d['records']),27)
    self.assertTrue(all(x['legacy_safe']==x['certified_safe'] for x in d['records']))
    self.assertTrue(all(x['same_grid'] for x in d['records'] if x['default']))
if __name__=='__main__':unittest.main()
