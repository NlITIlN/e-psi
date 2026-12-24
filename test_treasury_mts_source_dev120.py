import json,unittest
from fractions import Fraction as F
import treasury_mts_source_dev120 as m
class TestTreasuryCandidate(unittest.TestCase):
    def test_exact_persisted_receipt(self):
        self.assertEqual(m.build(),json.loads((m.R/'evidence/v36_dev120_treasury_source_candidate.json').read_bytes()))
    def test_display_units_and_sign(self):
        d=m.arithmetic()
        self.assertEqual(d['displayed_rows']['FY2026_April'],[837343,622319,-215024])
        self.assertEqual(d['displayed_monthly_sum'],[726039,1312681,586642])
        self.assertEqual(d['displayed_ytd_minus_monthly_sum'],[1,0,-1])
        self.assertTrue(d['each_displayed_outlays_minus_receipts_matches_deficit'])
    def test_joint_rounding_counterexample(self):
        d=m.arithmetic()
        worlds=d['hypothetical_rounding_worlds']
        self.assertNotEqual(worlds[0]['ytd'],worlds[1]['ytd'])
        for w in worlds:
            o,n,y=(tuple(map(F,w[k])) for k in ('october','november','ytd'))
            self.assertEqual(tuple(a+b for a,b in zip(o,n)),y)
            for vec in (o,n,y):self.assertEqual(vec[1]-vec[0],vec[2])
        self.assertFalse(d['actual_unrounded_values_identified'])
        self.assertFalse(d['actual_rounding_rule_identified'])
    def test_scope_and_no_science(self):
        d=m.build()
        self.assertTrue(d['seen'] and d['exclude_future_calibration_holdout'])
        self.assertFalse(d['diagnostic_screen']['known_collision'])
        self.assertEqual(d['diagnostic_screen']['status'],'unverified')
        self.assertEqual(d['full_historical_screen'],'pending')
        for k in ('independence_verified','legal_clearance','human_reference','scientific_admission','scientific_acceptance','model_training','model_dispatch','holdout_access','calibration_access'):self.assertFalse(d[k])
if __name__=='__main__':unittest.main()
