import unittest
import b_quantization_dev65_cuda_probe as p
PIN='78b79e7892b9960d9ad4ee80514dbaa79ce1ed224bdbfb9b562ab09bd6198685'
class TestDev65(unittest.TestCase):
 def test_no_arm_change(self):
  d=p.validate(PIN);old=p.strict_json(p.PREV.read_bytes())
  for k in ('commands','host_preload_bytes','host_cutoff_bytes','gpu_preload_mib','gpu_cutoff_mib','temperature_preload_c','temperature_cutoff_c','runtime_files','model_hashes','expected_props','roster_sha256','layers','load_mode'):
   self.assertEqual(d[k],old[k])
  self.assertEqual(d['device_discovery_capture'],'combined_file')
 def test_actual_static_receipt(self):
  d=p.strict_json(p.BLOCK.read_bytes());self.assertFalse(d['server_launched']);self.assertFalse(d['pipe_receipt']['verified']);self.assertEqual(len(d['pipe_receipt']['attempts']),2);self.assertEqual(d['file_receipt']['returncode'],0);self.assertIn('CUDA0: '+p.GPU,d['file_receipt']['output'])
 def test_discovery_mismatch_stops(self):
  a={'returncode':0,'stdout':'wrong','stderr':''};r=p.discover('q8',PIN,read=lambda:a,sleep=lambda _:self.fail('should stop'));self.assertFalse(r['verified']);self.assertEqual(len(r['attempts']),1)
if __name__=='__main__':unittest.main()