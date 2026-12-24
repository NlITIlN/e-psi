import base64,hashlib,json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent/'evidence/v36_dev170_integrated_regression.json'
PIN='f742cc6e9af33a131448c27d9ea3bcb7c618bffcd289424ea50a6d9cb16c60a0'
def sha(b):return hashlib.sha256(b).hexdigest()
class Dev170Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_envelopes(self):
        for x in self.r['files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['size']);self.assertEqual(sha(b),x['sha256'])
    def test_pinned_run(self):
        d=self.r;f=d['finish'];s=d['start']
        self.assertEqual(f['before'],f['after']);self.assertEqual(f['before'],s['before']);self.assertEqual(f['before']['head'],'3946ca9f16885795a193c1c120df1014d8706a46');self.assertEqual(f['before']['tracked_count'],1562)
        self.assertTrue(f['fingerprint_equal']);self.assertEqual(f['exit_code'],0);self.assertEqual(s['wrapper_sha256'],d['files']['run.py']['sha256']);self.assertEqual(f['stderr_sha256'],d['files']['stderr.log']['sha256'])
    def test_actual_footer(self):
        d=self.r;s=base64.b64decode(d['files']['stderr.log']['base64']).decode()
        self.assertRegex(s,r'Ran 1241 tests in 1046\.098s\s+OK \(skipped=1\)\s*$')
        self.assertEqual(len(re.findall(r' \.\.\. ok\s*$',s,re.M)),1240);self.assertEqual(len(re.findall(r' \.\.\. skipped ',s)),1)
        self.assertNotRegex(s,r'(?m) \.\.\. (?:ERROR|FAIL)\s*$')
        self.assertIn('test_b_quantization_dev58.TestPrecision.test_actual',d['result']['skipped_lines'][0])
    def test_no_grants(self):
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
