import json,unittest
from pathlib import Path
from synthetic_refinement_review_dev159 import report,parse,witnesses
D=Path(__file__).resolve().parent
class RefinementReview159(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev159_fictional_refinement_review.json').read_bytes()))
    def test_branch_disagreement_not_preference(self):
        r=self.r;self.assertEqual(r['provider_count'],3);self.assertEqual(r['rendered_response_branches'],4);self.assertFalse(r['qwen_preference_selected']);self.assertEqual(r['all_observed_branches_same_labels'],17);self.assertEqual(r['disputed_ids'],['ea220ea922']);self.assertEqual([r['branch_results'][x]['matching_labels'] for x in ('qwen_response_1','qwen_response_2','deepseek','gemini_ai_studio')],[17,18,18,18])
    def test_witness_not_closed_snapshot_bound(self):
        w=witnesses();self.assertEqual(w['period_union_witness'],50);self.assertEqual(w['disjoint_snapshot_union'],42);self.assertEqual(w['nested_period_union_witness'],17);self.assertTrue(w['attainable_difference_interval']['both_open'])
    def test_strict_parser(self):
        x='{"id":"a","label":"S","rationale":"ok"}'
        for s in (x+'\n'+x,x.replace('"S"','"X"'),x.replace('"a"','"b"'), ''):
            with self.assertRaises((ValueError,TypeError)):parse(s,{'a'})
    def test_no_grants(self):
        for k in ('scientific_admission','legal_clearance','human_reference','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        self.assertTrue(self.r['aggregate_branch_accuracy_not_independent_metric'])
if __name__=='__main__':unittest.main()
