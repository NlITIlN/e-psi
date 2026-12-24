import json,unittest
from fractions import Fraction as F
from pathlib import Path
from european_aggregate_intake_dev163 import audit
D=Path(__file__).resolve().parent
class EuropeanIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=audit()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev163_european_aggregate_intake.json').read_bytes()))
    def test_dft_motor_and_road_rounding(self):
        d=self.r['dft'];self.assertEqual(d['motor_total_billion'],'342.6');self.assertEqual(d['pedal_cycles_billion'],'3.7')
        for k,r in d['display_rounding_witnesses'].items():self.assertEqual(F(r['gap']),F('.1'));self.assertEqual(sum(map(F,r['hypothetical_exact_components'])),F(r['displayed_total']))
    def test_eurostat_possible_roundings(self):
        for den,num,d,n,p in [(F('516.55'),F('248.49'),517,248,F('48.1')),(F('511.49'),F('245.51'),511,246,F('48.0'))]:
            self.assertLess(abs(den-d),F('.5'));self.assertLess(abs(num-n),F('.5'));self.assertLess(abs(100*num/den-p),F('.05'))
    def test_conditional_incompatibility_not_cause(self):
        c=self.r['eurostat']['conditional_2014_check'];self.assertEqual(F(c['strict_lower_recycling_percent']),F(2075,48));self.assertGreater(F(c['gap_lower_bound']),0);self.assertFalse(c['actual_source_error_proven']);self.assertFalse(c['actual_cause_identified'])
    def test_policy_failure_not_clearance(self):
        self.assertTrue(self.r['dft']['licence_observed_in_publication']);self.assertFalse(self.r['dft']['standalone_ogl_policy_captured']);self.assertTrue(self.r['eurostat']['third_party_image_excluded'])
        for k in ('scientific_admission','independence_verified','legal_clearance','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
