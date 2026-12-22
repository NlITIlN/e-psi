import unittest
from fractions import Fraction as F
from math import log
from b_asymmetric_reference import *
from step3_r05_r06_suite import evaluate_block_r05

class TestAsym(unittest.TestCase):
    def test_exact_oracle(self):
        r=oracle_check(); self.assertEqual(r['T+'],(F(45,49),F(9,10),F(15,2))); self.assertEqual(r['T-'],(F(5,17),F(3,10),F(5,18)))
    def test_exact_bayes_zero_residual(self):
        d=logit_diagnostic({k:exact(k) for k in B_ARMS},step=F(0)); c=d['contrasts']; self.assertAlmostEqual(c['g_T']['point'],log(27)/2); self.assertAlmostEqual(c['b_T']['point'],log(25/12)/2)
        for k in ('g_T_residual','b_T_residual','d_C'): self.assertAlmostEqual(c[k]['point'],0,places=12)
        for x in ('residuals_p0','residuals_C'):
            for k,v in d[x].items(): self.assertAlmostEqual(v['point'],0,places=12)
    def test_rounded_oracle_compatible(self):
        v={k:x[1] for k,x in oracle_check().items()}; d=logit_diagnostic(v); c=d['contrasts']; self.assertAlmostEqual(c['g_T_residual']['point'],log(7/9)/2); self.assertAlmostEqual(c['b_T_residual']['point'],log(144/175)/2)
        self.assertTrue(c['g_T_residual']['within_rounding_band']); self.assertTrue(c['b_T_residual']['within_rounding_band'])
    def test_legacy_crosscheck_except_exact_prior(self):
        v={k:x[1] for k,x in oracle_check().items()}; d=logit_diagnostic(v)
        old=evaluate_block_r05(float(P0),{k:float(v[k]) for k in LR},[.6]*3,lr_map={k:float(x) for k,x in LR.items()})
        for k in set(d['contrasts'])-{'d_C'}:
            for f in ('point','band_low','band_high'): self.assertAlmostEqual(d['contrasts'][k][f],old['contrasts'][k][f],places=12)
        for k in LR:
            for f in ('point','band_low','band_high'): self.assertAlmostEqual(d['residuals_C'][k][f],old['residuals_C'][k][f],places=12)
    def test_off_grid_and_boundary(self):
        v={k:x[1] for k,x in oracle_check().items()}; v['T+']=F(91,100); self.assertEqual(logit_diagnostic(v)['status'],'off_grid'); v['T+']=F(1); self.assertEqual(logit_diagnostic(v)['status'],'boundary')
    def test_ties_even(self):
        self.assertEqual(grid_cell(F('0.55')),(F('0.525'),F('0.575'),False,False)); self.assertEqual(grid_cell(F('0.60')),(F('0.575'),F('0.625'),True,True)); self.assertEqual(grid_cell(F('1.0')),(F('0.975'),F(1),True,True))

if __name__=='__main__': unittest.main()
