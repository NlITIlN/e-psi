import json,unittest
from unittest.mock import patch
from pathlib import Path
import generic_math_review_dev186 as m
D=Path(__file__).resolve().parent
class FictionalReview186(unittest.TestCase):
    def test_exact_replay(self):self.assertEqual(m.report(),json.loads((D/'evidence/v36_dev186_fictional_generic_review.json').read_bytes()))
    def test_results_and_missing(self):
        r=m.report();self.assertEqual((r['submissions'],r['completed_final_answers']),(3,2));self.assertIsNone(r['providers'][-1]['final_answer'])
        e=r['independent_exact_reference'];self.assertEqual((e['equal'],e['unequal']),('512/19683','27/256'));self.assertEqual(e['breakpoint_tie']['at_breakpoint'],1)
        self.assertEqual([x['value'] for x in e['fixed_missing_pattern_cases']],['729/16384','4/27','27/256'])
    def test_pin_failure(self):
        with patch.dict(m.PINS,{next(iter(m.PINS)):'0'*64}):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
    def test_no_grants(self):
        r=m.report();self.assertTrue(r['no_preference_feedback'])
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(r[k],False)
if __name__=='__main__':unittest.main()
