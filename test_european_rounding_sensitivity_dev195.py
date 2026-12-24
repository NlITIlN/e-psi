import json,unittest
from fractions import Fraction as F
from pathlib import Path
from european_rounding_sensitivity_dev195 import BASE,NAMES,STEPS,check_witness,report,solve2014
D=Path(__file__).resolve().parent

def interval_oracle(values):
    g,d,r,p=map(F,values);lo=g-d-1;hi=g-d+1;assert lo>0
    low=100*(r-F(1,2))/hi;high=100*(r+F(1,2))/lo
    return low<p+F(1,20) and high>p-F(1,20)
class Dev195(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=json.loads((D/'evidence/v37_dev195_local_exact_lp_sensitivity.json').read_text(encoding='utf-8'))
    def test_exact_replay(self):self.assertEqual(report(),self.r)
    def test_independent_interval_oracle(self):
        self.assertFalse(interval_oracle(BASE));self.assertFalse(self.r['baseline']['feasible'])
        for row in self.r['candidate_perturbations']:
            vals=list(map(F,row['values']));self.assertEqual(row['feasible'],interval_oracle(vals))
            if row['feasible']:self.assertTrue(check_witness(vals,row['witness']))
        self.assertEqual(len(self.r['candidate_perturbations']),24)
    def test_single_field_minima_and_direction(self):
        self.assertEqual(self.r['minimum_abs_display_steps_in_prespecified_grid'],dict(zip(NAMES,(2,2,1,2),strict=True)))
        expected={'generated_2024':{2,3},'increase_2014_to_2024':{-2,-3},'recycled_2014':{-1,-2,-3},'displayed_rate_2014':{2,3}}
        for n in NAMES:
            self.assertEqual({x['display_steps'] for x in self.r['candidate_perturbations'] if x['field']==n and x['feasible']},expected[n])
    def test_no_inferences_or_external_dispatch(self):
        for k in ('actual_source_error_proven','actual_cause_identified','scientific_admission','independent_semantic_review','source_dispatch','model_training','calibration_access','holdout_access','material_use_clearance'):self.assertIs(self.r[k],False)
        self.assertTrue(self.r['dfT_hypothetical_witness']);self.assertTrue(all(self.r['eurostat_ratio_witnesses'].values()))
if __name__=='__main__':unittest.main()
