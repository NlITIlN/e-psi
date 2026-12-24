import json,unittest
from fractions import Fraction as F
import nlm_authors_source_dev126 as m
class TestNlmAuthorsSource(unittest.TestCase):
    def test_exact_persisted_receipt(self):
        self.assertEqual(m.build(),json.loads((m.R/'evidence/v36_dev126_nlm_source_candidate.json').read_bytes()))
    def test_conditional_denominator(self):
        d=m.arithmetic()
        self.assertEqual([d['rows'][k]['conditional_rounded'] for k in m.ROWS],['439/100','319/50','589/100'])
        self.assertEqual([d['rows'][k]['all_records_rounded'] for k in m.ROWS],['43/10','158/25','581/100'])
        self.assertTrue(d['conditional_denominator_matches_all_three'] and d['all_records_denominator_matches_none'])
    def test_rounding_boundary(self):
        d=m.arithmetic()
        self.assertEqual(F(d['near_6_385_midpoint_margin']),F(43721,907514600))
        self.assertGreater(F(d['near_6_385_midpoint_margin']),0)
        self.assertFalse(d['actual_mean_rounding_rule_identified'])
    def test_source_pins_and_policy_redirect(self):
        e=m.verify_local()
        self.assertEqual(e['source']['sha256'],m.SOURCE_SHA)
        self.assertEqual(e['redirect']['sha256'],m.REDIRECT_SHA)
        self.assertEqual(e['policy']['sha256'],m.POLICY_SHA)
    def test_never_admit(self):
        d=m.build()
        self.assertTrue(d['seen'] and d['exclude_future_calibration_holdout'])
        self.assertFalse(d['diagnostic_screen']['known_collision'])
        self.assertEqual(d['diagnostic_screen']['status'],'unverified')
        for k in ('independence_verified','legal_clearance','human_reference','scientific_admission','scientific_acceptance','model_training','model_dispatch','holdout_access','calibration_access'):self.assertFalse(d[k])
if __name__=='__main__':unittest.main()
