import unittest
from b_runner_dev01 import strict_json
from b_seed_covariance_dev39_receipt import PATH,replay
from b_seed_covariance_dev39_corr_audit import PATH as AUDIT,build
class SeedCovarianceReceipt(unittest.TestCase):
    def test_exact_raw_replay(self):
        d=replay(strict_json(PATH.read_bytes()))
        a,b=[d['summary'][m] for m in ('1.7b','8b')]
        self.assertEqual((a['counts']['transport_ok'],b['counts']['transport_ok']),(54,54))
        self.assertEqual((a['counts']['grid_valid'],b['counts']['grid_valid']),(35,54))
        self.assertEqual((a['counts']['oracle_match'],b['counts']['oracle_match']),(8,9))
        self.assertEqual((len(a['paired_seed']['strict_logit_complete_seeds']),len(b['paired_seed']['strict_logit_complete_seeds'])),(0,6))
    def test_exact_correlation_audit(self):
        d=build();self.assertEqual(strict_json(AUDIT.read_bytes()),d)
        a,b=[d['models'][m] for m in ('1.7b','8b')]
        self.assertEqual(a['constant_arms'],['W+','C1','C2'])
        self.assertEqual(b['constant_arms'],['T+','C1'])
        self.assertTrue(all(x['exact']['state']=='undefined_zero_variance' for x in a['control_pairs']))
        self.assertEqual(b['control_pairs'][-1]['exact']['squared'],'2/5')
        self.assertEqual(b['control_pairs'][-1]['exact']['sign'],1)
        self.assertTrue(d['original_unchanged'])