import json,unittest
from pathlib import Path
from review_attribution_dev173 import report,sha,canonical,P
D=Path(__file__).resolve().parent
class ReviewAttribution173(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report();cls.prior=json.loads(P.read_bytes())
    def test_exact_replay(self):
        p=D/'evidence/v36_dev173_review_attribution_preflight.json' if (D/'evidence').is_dir() else D/'v36_dev173_review_attribution_preflight.json'
        self.assertEqual(self.r,json.loads(p.read_bytes()))
    def test_only_attribution_and_instruction_changed(self):
        for kind in ('source_checks','claim_checks'):
            for a,b in zip(self.r[kind],self.prior[kind],strict=True):
                x=dict(a['payload']);attr=x.pop('attribution')
                self.assertIn('retrieved 24 December 2026',attr);self.assertIn('Own-word',attr)
                if kind=='claim_checks':
                    self.assertTrue(x['instruction'].endswith('do not retrieve or use the cited webpage to judge the closed dossier.'))
                    x['instruction']=x['instruction'].removesuffix(' The citation is attribution only: do not retrieve or use the cited webpage to judge the closed dossier.')
                self.assertEqual(x,b['payload']);self.assertEqual(a['previous_payload_sha256'],b['payload_sha256'])
                self.assertEqual(a['payload_sha256'],sha(canonical(a['payload'])))
        self.assertEqual(self.r['private_join'],self.prior['private_join'])
    def test_provider_handling_unverified(self):
        self.assertEqual(set(self.r['provider_screen']),{'DeepSeek','Qwen','Gemini AI Studio'})
        self.assertTrue(all(x['verified_no_training_for_exact_account'] is False for x in self.r['provider_screen'].values()))
        self.assertEqual(self.r['approved_recipients'],[])
    def test_no_grants(self):
        for k in ('source_material_use_verified','owner_approved_exact_scope','dispatch_authorized','model_training','human_reference','scientific_admission','independence_verified','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
        self.assertEqual(self.r['actual_submissions'],0)
if __name__=='__main__':unittest.main()
