import json,unittest
from unittest.mock import patch
from fractions import Fraction as F
import synthetic_review_complete_dev142 as m
class TestCompleteFictionalReview(unittest.TestCase):
    def test_exact_replay(self):
        path=m.D/'evidence/v36_dev142_complete_fictional_review.json' if (m.D/'evidence').is_dir() else m.D/'v36_dev142_complete_fictional_review.json'
        self.assertEqual(m.report(),json.loads(path.read_bytes()))
    def test_observed_labels_and_ambiguity(self):
        r=m.report()
        self.assertEqual(r['reviewer_label_agreement'],{'Qwen4-Max':24,'DeepSeek':24,'Gemini Neon':24})
        self.assertEqual((r['observed_judgments'],r['planned_judgments']),(72,72))
        self.assertEqual(r['wording_flags'][0]['reviewers'],['Qwen4-Max','Gemini Neon'])
        self.assertTrue(r['author_labels_unchanged'])
        self.assertEqual(r['reason_corrections'][0]['label_retained'],'unsupported')
    def test_nonidentified_rounding(self):
        z=m.exact_checks();self.assertEqual(z['truncation_values'],z['round_to_nearest_values'])
        self.assertNotEqual(z['dictionary_shares'],z['truncation_values'])
        self.assertFalse(z['rounding_convention_identified'] or z['latent_amount_identified'] or z['derivation_identified'])
        self.assertEqual([tuple(map(round,map(F,x))) for x in z['rounding_worlds']],[(17,24),(17,24)])
    def test_no_grants_and_pin(self):
        d=m.report()
        for k in ('independent_semantic_review_of_dev138','scientific_admission','independence_verified','human_reference','model_training','calibration_access','holdout_access'):self.assertIs(d[k],False)
        self.assertEqual(d['new_model_under_test_calls'],0)
        with patch.object(m,'GPIN','0'*64):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):m.report()
if __name__=='__main__':unittest.main()
