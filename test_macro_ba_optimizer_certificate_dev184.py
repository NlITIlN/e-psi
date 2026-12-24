import json,unittest
from fractions import Fraction as F
from pathlib import Path
from macro_ba_optimizer_certificate_dev184 import certificate,breakpoint_reference,report
D=Path(__file__).resolve().parent
class MacroBAOptimizerCertificate184(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev184_macro_ba_optimizer_certificate.json').read_bytes()))
    def test_exhaustive_counts(self):
        r=self.r;self.assertEqual(r['checked_vectors'],6*sum(4**k for k in range(2,7)))
        self.assertEqual((r['capped_cases'],r['breakpoint_tie_cases']),(14130,1919))
        self.assertEqual(sum(r['by_class_count'].values()),r['checked_vectors'])
    def test_known_examples(self):
        c=self.r['examples'];self.assertEqual(c['balanced_16']['p'],['4/5']*4)
        self.assertEqual(c['imbalanced_16']['value'],'1331/3375');self.assertEqual(c['exact_breakpoint']['at_breakpoint'],1)
        self.assertEqual(c['high_target']['p'],['24/25','1','1','1'])
    def test_ties_and_permutations(self):
        l,p=breakpoint_reference([3,1],F(2,3));self.assertEqual((l,p),(F(1,3),(F(1),F(1,3))))
        self.assertEqual(certificate([13,1,1,1],F(4,5))['value'],certificate([1,1,1,13],F(4,5))['value'])
    def test_invalid_no_grants(self):
        for c,t in [([1],F(1,2)),([2,0],F(1,2)),([1,2],F(1)),([1,2],F(0))]:
            with self.assertRaises(ValueError):breakpoint_reference(c,t)
        for k in ('scientific_admission','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
