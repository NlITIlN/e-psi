import unittest
from seed_dependence_dev43 import build,PATH,exact_size,covariance_components
from b_runner_dev01 import strict_json
class SeedDependenceDev43(unittest.TestCase):
    def test_receipt(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual((d['matrix']['1.7b']['nonconstant_nullity'],d['matrix']['8b']['nonconstant_nullity']),(1,3))
        self.assertEqual(d['matrix']['1.7b']['corrected_five_minor'],193160)
        self.assertEqual(d['matrix']['1.7b']['wminus_seed2_minus_seed6'],0)
    def test_zero_covariance_not_permutation_null(self):
        d=exact_size();self.assertEqual(d['exact_rejection_probability'],'18144/78125')
        self.assertEqual(d['sequence_count'],2187)
        self.assertEqual(len(d['reject_count_states']),8)
    def test_components(self):
        d=covariance_components();self.assertEqual(d['within_cell_total_variance'],'2')
        self.assertEqual(d['same_seed_covariance_by_root'],{'-1':'-1','1':'1'})
        self.assertEqual(d['average_conditional_covariance'],'0')