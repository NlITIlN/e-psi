import unittest
from fractions import Fraction as F
from review_qwen_dev22 import checks,projected_formula,projected_direct,observed_feasible,verify_excerpts,BASE
class QwenDev22(unittest.TestCase):
    def test_exact_five_excerpts(self):
        rows=verify_excerpts(BASE/'evidence/qwen_dev22_excerpts');self.assertEqual(len(rows),5)
    def test_projection_and_observed_feasibility(self):
        d=checks();self.assertEqual((d['observed_feasible_vectors'],d['projected_vectors'],d['enumerated_subset_assignments']),(612,205,5054));self.assertEqual(d['qwen_fixture_projected_points'],6)
        self.assertTrue(observed_feasible(3,3,1,(2,1,1)));self.assertFalse(observed_feasible(3,3,1,(3,1,1)))
        self.assertEqual(projected_formula(1,2),projected_direct(1,2))
    def test_separate_support_from_counts(self):
        d=checks();self.assertTrue(d['redundant_relation_no_effect']);self.assertEqual(d['nonredundant_support_same_multiplicity_changed'],[2,1]);self.assertEqual(d['qwen_constrained_k1_point'],['0','1/4'])
    def test_fixed_cutoff_not_eventual(self):
        d=checks();self.assertEqual(d['refusal_cutoff'],['1/8','3/8']);self.assertEqual(d['refusal_eventual'],['1/8','5/8'])
