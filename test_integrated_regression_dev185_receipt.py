import base64,hashlib,json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent/'evidence/v36_dev185_integrated_regression.json'
PIN='e38882f134c83496739826d3710ae60076ec216a3afdde01f469acfb26610e03'
def sha(b):return hashlib.sha256(b).hexdigest()
class Dev185Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_envelopes(self):
        for x in self.r['files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['size']);self.assertEqual(sha(b),x['sha256'])
    def test_pinned_run(self):
        d=self.r;f=d['finish'];s=d['start']
        self.assertEqual(f['before'],f['after']);self.assertEqual(f['before'],s['before']);self.assertEqual(f['before']['head'],'13e55728d46c173b97f394dbe925f881ec2eef4a');self.assertEqual(f['before']['tracked_count'],1624)
        self.assertTrue(f['fingerprint_equal']);self.assertEqual(f['exit_code'],0);self.assertEqual(s['wrapper_sha256'],d['files']['run.py']['sha256']);self.assertEqual(f['stderr_sha256'],d['files']['stderr.log']['sha256'])
    def test_actual_footer(self):
        d=self.r;s=base64.b64decode(d['files']['stderr.log']['base64']).decode()
        self.assertRegex(s,r'Ran 1303 tests in 1056\.478s\s+OK \(skipped=1\)\s*$')
        self.assertEqual(len(re.findall(r' \.\.\. ok\s*$',s,re.M)),1302);self.assertEqual(len(re.findall(r' \.\.\. skipped ',s)),1)
        self.assertNotRegex(s,r'(?m) \.\.\. (?:ERROR|FAIL)\s*$')
        self.assertIn('test_b_quantization_dev58.TestPrecision.test_actual',d['result']['skipped_lines'][0])
    def test_no_grants(self):
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
