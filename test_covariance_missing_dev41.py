import unittest
from fractions import Fraction as F
from covariance_missing_dev41 import checks,cov,corr_class,support
class CovarianceMissingDev41(unittest.TestCase):
    def test_exact_fixtures(self):
        from pathlib import Path
        from b_runner_dev01 import canonical
        d=checks();self.assertEqual((Path(__file__).parent/'evidence/v36_covariance_missing_dev41_2026-12-23.json').read_bytes(),canonical(d));self.assertEqual((d['all_three_row_rosters'],d['all_filtered_completions']),(4096,46656))
        self.assertEqual(d['pairwise_matrix_determinant'],'-4');self.assertEqual(d['possible_nonzero_corr_signs'],[-1,1])
        self.assertEqual((d['covariance_min'],d['covariance_max']),('-8/75','17/75'))
    def test_undefined_and_counts(self):
        self.assertIsNone(corr_class(cov([(F(0),F(0)),(F(0),F(1))])))
        s=support([(F(0),None),(F(1),None)],[F(0),F(1)])
        self.assertEqual(sum(s.values()),4)
        self.assertIn(None,{c for v,c in s})
    def test_no_probability_assumption(self):
        d=checks();self.assertTrue(d['no_probabilities_assigned']);self.assertFalse(d['scientific_acceptance'])
