import unittest
from b_seed_covariance_dev39_plan import make,keys,manifest,validate,load,SEEDS
from b_runner_dev01 import MODELS
class BSeedCovariancePlan(unittest.TestCase):
    def test_exact_frozen_plan(self):
        p,k,m=load();self.assertEqual(len(p),108);self.assertEqual(len(k),108)
        self.assertEqual(len({x['dispatch_id'] for x in p}),108)
        self.assertEqual({x['payload']['seed'] for x in p},set(SEEDS))
        self.assertEqual({x['payload']['temperature'] for x in p},{.4})
        self.assertFalse(m['random_population_covariance_claimed'])
        self.assertFalse(m['scientific_acceptance'])
    def test_mismatch_rejected(self):
        p=make();k=keys(p);m=manifest(p,k);p[0]['payload']['seed']=99
        with self.assertRaises(ValueError):validate(p,k,m)