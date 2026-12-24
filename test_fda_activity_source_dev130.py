import json,unittest
from fractions import Fraction as F
import fda_activity_source_dev130 as m
class TestFdaSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=m.build()
    def test_receipt_replay(self):
        self.assertEqual(self.d,json.loads((m.R/'evidence/v36_dev130_fda_source_candidate.json').read_bytes()))
    def test_nested_metrics(self):
        z=self.d['reference'];h=self.d['source_evidence']['hierarchy']
        self.assertEqual(z['erroneous_parent_plus_children']-z['annual_approvals'],314)
        self.assertEqual([x['parent_inclusion'] for x in h],[False,True,True,True,False,True,True])
        self.assertEqual(z['imminent_actions_two_distinct_parent_paths'],[['Approvals',85],['Tentative Approvals',46]])
    def test_stock_not_annual_flow(self):
        z=self.d['reference']
        self.assertEqual(z['monthly_pending_sum'],16223)
        self.assertEqual(F(z['monthly_pending_arithmetic_mean']),F(16223,12))
        self.assertEqual(z['september_pending'],1327)
        self.assertIs(z['annual_unique_pending_identified'],False)
    def test_mean_and_median_not_identified(self):
        z=self.d['reference']
        self.assertEqual(z['approval_action_quarter_counts'],[187,170,193,139])
        self.assertNotEqual(F(z['unweighted_quarter_mean_of_displayed_means']),F(z['conditional_weighted_mean_if_cohort_counts_match']))
        for k in ('cohort_identity_established','annual_approval_time_mean_identified','annual_median_identified'):self.assertIs(z[k],False)
    def test_no_grants(self):
        for k in ('independence_verified','legal_clearance','human_reference','scientific_admission','scientific_acceptance','model_training','model_dispatch','holdout_access','calibration_access'):self.assertIs(self.d[k],False)
        self.assertTrue(self.d['seen'] and self.d['exclude_future_calibration_holdout'])
if __name__=='__main__':unittest.main()
