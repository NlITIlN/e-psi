import json,unittest
import synthetic_snapshot_witness_dev140 as m
class TestSnapshotWitness(unittest.TestCase):
    def test_receipt_replay(self):
        self.assertEqual(m.report(),json.loads((m.R/'evidence/v36_dev140_partial_review_witness.json').read_bytes()))
    def test_snapshot_and_full_period_bounds(self):
        w=m.worlds()
        self.assertEqual(w['snapshot_union_bounds'],[102,277])
        self.assertEqual(w['attainable_snapshot_unions'],[102,155,277])
        self.assertEqual(w['period_union_lower'],102)
        self.assertEqual(w['period_union_size_with_1000_transients'],1277)
        self.assertIsNone(w['period_union_upper'])
        self.assertFalse(w['overlap_forced'])
    def test_no_imputation_or_grants(self):
        r=m.report();self.assertEqual((r['observed_judgments'],r['planned_judgments'],r['label_changes']),(48,72,0))
        self.assertEqual(r['unresolved_reviewer'],'Gemini Neon')
        for k in ('scientific_admission','independence_verified','human_reference','model_training','calibration_access','holdout_access'):self.assertIs(r[k],False)
if __name__=='__main__':unittest.main()
