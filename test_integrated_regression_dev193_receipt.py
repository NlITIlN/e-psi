import base64,hashlib,json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent/'evidence/v37_dev193_integrated_regression.json'
PIN='fe3482ae5d9932093220ef39a0830aaea45298bf9c0d8b10ca466fd0fdd59427'
def sha(b):return hashlib.sha256(b).hexdigest()
class Dev193Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_envelopes(self):
        for x in self.r['files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['size']);self.assertEqual(sha(b),x['sha256'])
    def test_pinned_run(self):
        d=self.r;f=d['finish'];s=d['start']
        self.assertEqual(f['before'],f['after']);self.assertEqual(f['before'],s['before']);self.assertEqual(f['before']['head'],'83e17a55fc1a39d05a9e4c994e05472e548ea807');self.assertEqual(f['before']['tracked_count'],1658)
        self.assertTrue(f['fingerprint_equal']);self.assertEqual(f['exit_code'],0);self.assertEqual(s['wrapper_sha256'],d['files']['run.py']['sha256']);self.assertEqual(f['stderr_sha256'],d['files']['stderr.log']['sha256'])
    def test_owner_draft_hashes(self):
        self.assertEqual(self.r['finish']['before']['owner_draft_sha256'], {'docs/v36_overnight_2026-12-23_draft.md':'acc45f151206a3e1f989d6acd249823d0337b61f6e64e43dfe276459a0a96638','docs/v36_passport_supplement_2026-12-23_0855_draft.md':'9c0a02e932fdd23954f1547448b89b2689ac8d8f5f80414e48b06f95a44fc75f'})
    def test_actual_footer(self):
        d=self.r;s=base64.b64decode(d['files']['stderr.log']['base64']).decode()
        self.assertRegex(s,r'Ran 1329 tests in 1053\.112s\s+OK \(skipped=1\)\s*$')
        self.assertEqual(len(re.findall(r' \.\.\. ok\s*$',s,re.M)),1328);self.assertEqual(len(re.findall(r' \.\.\. skipped ',s)),1)
        self.assertNotRegex(s,r'(?m) \.\.\. (?:ERROR|FAIL)\s*$')
        self.assertIn('test_b_quantization_dev58.TestPrecision.test_actual',d['result']['skipped_lines'][0])
    def test_no_grants(self):
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
