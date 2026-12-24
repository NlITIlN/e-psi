import json,unittest
from pathlib import Path
from fractions import Fraction as F
from macro_ba_dependence_envelope_dev187 import report,envelope,assess,coupled_joint
D=Path(__file__).resolve().parent
class DependenceEnvelope187(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev187_macro_ba_dependence_envelope.json').read_bytes()))
    def test_balanced_boundary(self):
        c=self.r['cases'];self.assertEqual(c['balanced_three']['lower'],'8/27');self.assertEqual(c['balanced_A_16']['lower'],'256/625')
        self.assertEqual(c['balanced_A_52']['status'],'selected_test_no_rejection')
        self.assertEqual(c['balanced_A_56']['status'],'conditional_all_correct_pass')
        self.assertEqual(c['balanced_A_56_unknown']['status'],'no_rejection_event_unestablished')
        self.assertGreater(F(4,5)**13,F(1,20));self.assertLessEqual(F(4,5)**14,F(1,20))
    def test_unequal_bracket(self):
        e=envelope([1,3,6],F(2,3),1000000);lo,hi=e['z_lower'],e['z_upper']
        self.assertLessEqual(lo**6+lo**2+lo,2);self.assertGreaterEqual(hi**6+hi**2+hi,2)
        self.assertGreater(e['lower'],F(2,5));self.assertLess(e['upper'],F(41,100))
        self.assertEqual(e['lower'],lo**6);self.assertEqual(e['upper'],hi**6)
    def test_coupling_marginals_exact(self):
        r=self.r;self.assertEqual(len(r['exact_couplings']),64)
        for w in r['exact_couplings']+[r['balanced_example_coupling']]:
            self.assertTrue(w['within_group_marginal_product_verified'])
            self.assertEqual(F(w['joint_all_correct']),min(map(F,w['group_success_probabilities'])))
        self.assertEqual(r['balanced_example_coupling']['joint_all_correct'],'8/27')
    def test_bad_inputs_and_no_grants(self):
        for c,t in [([1],F(1,2)),([1,0],F(1,2)),([1009,1013],F(4,5)),([1,2],F(1))]:
            with self.assertRaises(ValueError):envelope(c,t)
        with self.assertRaises(ValueError):coupled_joint([1,2],[F(1,2),F(2)])
        for k in ('scientific_admission','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
