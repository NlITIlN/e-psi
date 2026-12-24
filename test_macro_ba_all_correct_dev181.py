import json,unittest
from pathlib import Path
from fractions import Fraction as F
from macro_ba_all_correct_dev181 import assess,max_all_correct,report,row
D=Path(__file__).resolve().parent
class AllCorrectMacroBA181(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev181_macro_ba_all_correct_reference.json').read_bytes()))
    def test_balanced_boundary_and_imbalance(self):
        c=self.r['cases']
        self.assertEqual(c['balanced_12']['status'],'selected_test_no_rejection')
        self.assertEqual(c['balanced_16']['status'],'conditional_all_correct_pass')
        self.assertEqual(F(c['balanced_16']['max_null_all_correct_probability']),F(4,5)**16)
        p,w=max_all_correct([1,1,1,13],F(4,5))
        self.assertEqual(p,(F(11,15),F(11,15),F(11,15),F(1)));self.assertEqual(w,F(11,15)**3)
        self.assertEqual(c['imbalanced_16']['status'],'selected_test_no_rejection')
    def test_unresolved_and_known_error(self):
        c=self.r['cases'];self.assertEqual(c['balanced_16_one_unknown']['status'],'unresolved_possible_all_correct')
        self.assertEqual(c['balanced_16_one_known_error']['status'],'selected_test_no_rejection')
        self.assertFalse(c['balanced_16_one_unknown']['all_correct_observed'])
    def test_optimizer_and_exact_boundary(self):
        p,v=max_all_correct([1,1],F(1,2));self.assertEqual(p,(F(1,2),F(1,2)));self.assertEqual(v,F(1,4))
        self.assertEqual(assess(row([1,1]),target=F(1,2),alpha=F(1,4))['status'],'conditional_all_correct_pass')
        self.assertEqual(assess(row([1,1]),target=F(1,2),alpha=F(249,1000))['status'],'selected_test_no_rejection')
    def test_invalid_and_no_grants(self):
        for counts,target in [([1,0],F(4,5)),([1],F(4,5)),([True,2],F(4,5)),([1,2],F(1))]:
            with self.assertRaises(ValueError):max_all_correct(counts,target)
        for k in ('scientific_admission','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        for v in self.r['cases'].values():self.assertFalse(v['scientific_acceptance'] or v['independence_verified'])
if __name__=='__main__':unittest.main()
