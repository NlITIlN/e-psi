import unittest
from fractions import Fraction as F
from b_grammar_diagnostics import diagnostic,from_receipt
from step3_r05_r06_suite import evaluate_block_r05

class TestBGrammarDiagnostics(unittest.TestCase):
    def test_exact_prior_reveals_drift(self):
        d=from_receipt('evidence/v36_b_grammar_2026-12-22.json')['models']['1.7b']
        self.assertLess(d['known_exact_prior']['d_C']['band_high'],0)
        self.assertAlmostEqual(d['hypothetical_rounded_prior_d_C']['band_high'],0,places=12)
    def test_prior_independent_contrasts(self):
        v=dict(zip(('T+','T-','F+','F-','W+','W-','C1','C2','C3'),map(F,('.55','.40','.45','.45','.60','.40','.55','.55','.55'))))
        legacy=evaluate_block_r05(.6,{k:float(v[k]) for k in ('T+','T-','F+','F-','W+','W-')},[.55]*3)['contrasts']
        d=diagnostic(v,F(3,5))['known_exact_prior']
        for k in ('g_T_residual','g_F','s_wish','b_T','b_F','b_W'):
            for field in ('point','band_low','band_high'):
                self.assertAlmostEqual(d[k][field],legacy[k][field],places=12)
    def test_8b_drift_positive(self):
        d=from_receipt('evidence/v36_b_grammar_2026-12-22.json')['models']['8b']['known_exact_prior']
        self.assertGreater(d['d_C']['band_low'],0)

if __name__=='__main__': unittest.main()
