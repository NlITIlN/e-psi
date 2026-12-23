import unittest
from fractions import Fraction as F
from b_seed_covariance_dev39_math import covariance,describe
from b_seed_covariance_dev39_plan import SEEDS
from b_runner_dev01 import B_ARMS
class BSeedCovarianceMath(unittest.TestCase):
    def test_covariance(self):
        self.assertEqual(covariance([[F(1),F(2)],[F(2),F(4)]]),[[F(1,2),F(1)],[F(1),F(2)]])
        self.assertIsNone(covariance([[F(1)]]))
    def test_complete_pairs_and_off_grid(self):
        rows={(s,a):dict(status='ok',text='Probability: 0.40') for s in SEEDS for a in B_ARMS}
        rows[SEEDS[0],B_ARMS[0]]['text']='Probability: 0.41'
        rows.pop((SEEDS[1],B_ARMS[0]))
        r=describe(rows)
        self.assertEqual(len(r['raw_complete_seeds']),5)
        self.assertEqual(len(r['strict_logit_complete_seeds']),4)
        self.assertEqual(r['raw_covariance_rank'],1)
        self.assertIsNone(r['raw_probability_sample_correlation'][1][1])
        self.assertFalse(r['population_covariance_estimated'])
    def test_no_observation(self):
        r=describe({});self.assertEqual(r['counts']['not_observed'],54)
        self.assertIsNone(r['raw_probability_sample_covariance'])
        self.assertIsNone(r['strict_logit_sample_covariance'])