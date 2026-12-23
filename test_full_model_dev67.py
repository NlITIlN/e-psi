"""Receipt integrity and independent math checks for Dev67."""
from pathlib import Path
import hashlib,json,runpy,unittest,subprocess,sys
ROOT=Path(__file__).resolve().parent/'evidence/v36_dev67_full_model'
PIN='77c3c020a49d7580fa1841f8e99e839baba1023c18f155691e94f60bb9095c64'
class TestFullModelDev67(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  b=(ROOT/'receipt.json').read_bytes();assert hashlib.sha256(b).hexdigest()==PIN;cls.r=json.loads(b)
 def test_locked_files(self):
  for n,h in self.r['files'].items():self.assertEqual(hashlib.sha256((ROOT/n).read_bytes()).hexdigest(),h)
  self.assertFalse(self.r['scientific_acceptance']);self.assertFalse(self.r['independence_claimed']);self.assertFalse(self.r['model_training']);self.assertTrue(self.r['submitted_once'])
 def test_oracle(self):
  key=json.loads((ROOT/'key.json').read_bytes());self.assertEqual(json.loads(json.dumps(runpy.run_path(str(ROOT/'oracle.py'))['compute']())),key)
 def test_independent(self):
  v=subprocess.run([sys.executable,'-B',str(ROOT/'crosscheck.py')],capture_output=True,check=True);self.assertEqual(json.loads(v.stdout),self.r['independent_checks']);self.assertEqual(len(json.loads(v.stdout)),10)
 def test_response_anchor_census(self):
  s=(ROOT/'deepseek_response.md').read_text(encoding='utf-8');sections={x[0]:x[1] for x in (a.split('\n',1) for a in s.split('## ')[1:])};self.assertEqual(set(sections),{x['id'] for x in self.r['rows']});self.assertEqual(len(sections),10);self.assertEqual(self.r['math_targets_agree'],10)
  for x in self.r['rows']:
   for token in x['anchors']:self.assertIn(token,sections[x['id']])
 def test_zero_bound(self):
  v=subprocess.run([sys.executable,'-B',str(ROOT/'test_zero_event_heterogeneity_dev68.py'),'-v'],capture_output=True,check=True);self.assertIn('Ran 4 tests',v.stderr.decode());self.assertIn('OK',v.stderr.decode());self.assertEqual(self.r['dev68_exact_grid_cases'],9330)
if __name__=='__main__':unittest.main()