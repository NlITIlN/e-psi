import copy,json,unittest
from intake_manifest_reference import packet,validate,a_roots
class TestIntakeManifest(unittest.TestCase):
    def test_candidate_counts(self):
        a=a_roots();self.assertEqual(len(a),14);self.assertEqual(sum(r['authored_count'] for r in a),65);self.assertTrue(all(not r['admitted'] and r['exclude_future_calibration_holdout'] for r in a))
    def test_frozen_inventory(self):
        p=packet();self.assertTrue(validate(p));self.assertTrue(p['candidate_index_frozen']);self.assertFalse(p['corpus_frozen']);self.assertFalse(p['human_gold']);self.assertEqual(len(p['B']['roots']),4);self.assertEqual(len(p['C']['roots']),5)
    def test_reject_false_admission(self):
        p=packet();p['scientific_train_frozen']=True
        with self.assertRaises(ValueError):validate(p)
    def test_reject_changed_content(self):
        p=packet();p['A']['roots'][0]['artifacts'][0]['sha256']='0'*64
        with self.assertRaises(ValueError):validate(p)
    def test_reject_future_holdout_leak(self):
        p=packet();p['B']['roots'][0]['exclude_future_calibration_holdout']=False
        with self.assertRaises(ValueError):validate(p)
if __name__=='__main__':unittest.main()
