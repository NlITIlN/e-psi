import json,unittest
from fractions import Fraction as F
from pathlib import Path
from aggregate_source_intake_dev152 import audit
D=Path(__file__).resolve().parent
class AggregateIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=audit()
    def test_exact_persisted_receipt(self):self.assertEqual(json.loads(json.dumps(self.r)),json.loads((D/'evidence/v36_dev152_aggregate_source_intake.json').read_text(encoding='utf-8')))
    def test_ncua_nested_and_vintage(self):
        n=self.r['ncua'];v=n['selected_pdf_rows_2024Q4_2025Q3_2025Q4_pct_abs'];self.assertEqual(F(v['Number of members'][2])-F(v['Number of members'][0]),F(12,5));self.assertEqual(F(v['Number of members'][2])-F(v['Number of members'][1]),F(-1,10));self.assertEqual(sum(n['complex_breakdown'][:2]),n['complex_breakdown'][2]);self.assertEqual(n['growth_diagnostics']['Total assets']['difference_from_displayed'],'1257/10')
    def test_blm_flows_and_missing(self):
        b=self.r['blm'];self.assertEqual(b['placements_minus_removals'],227);self.assertEqual(b['trained2020_missing'],[None]*3);self.assertEqual(b['reference_date'],'2026-03-01');self.assertEqual(b['offrange_reference'],'May 2026');self.assertEqual(b['estimate_delta'],85466-73130)
    def test_403_remains_discovery(self):self.assertEqual(self.r['ssa_statuses'],[403,403]);self.assertTrue(self.r['ssa_discovery_only'])
    def test_no_grants(self):
        for k in ('scientific_admission','independence_verified','source_dispatch','model_training','holdout_access','calibration_access'):self.assertIs(self.r[k],False)
        self.assertEqual(len(self.r['original_and_policy_hashes']),5);self.assertEqual(len(self.r['pdf_derivative_hashes']),4)
if __name__=='__main__':unittest.main()
