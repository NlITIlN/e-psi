import unittest
import b_quantization_dev64_cuda_probe as p
PIN='a68b2c37a6abb8b4838ae8476a8cd1e130127c1d87452b0e957cca07802eff7e'
class TestDev64(unittest.TestCase):
 def test_new_loading_only(self):
  d=p.validate(PIN);old=p.strict_json(p.PREV.read_bytes())
  for tag in ('q4','q8'):self.assertEqual(d['commands'][tag],old['commands'][tag]+['--load-mode','none'])
  for k in ('host_preload_bytes','host_cutoff_bytes','gpu_preload_mib','gpu_cutoff_mib','runtime_files','model_hashes','expected_props','roster_sha256','layers'):
   self.assertEqual(d[k],old[k])
  self.assertFalse(d['scientific_acceptance']);self.assertFalse(d['model_training']);self.assertEqual(d['load_mode'],'none')
 def test_safety_not_relaxed(self):
  g={'free_mib':5955,'utilization_percent':0,'temperature_c':55}
  self.assertTrue(p.gate(9*2**30,g));self.assertFalse(p.gate(8*2**30,g));self.assertFalse(p.gate(9*2**30,dict(g,temperature_c=71)));self.assertFalse(p.safe(2**30,g));self.assertFalse(p.safe(2*2**30,dict(g,free_mib=1535)));self.assertFalse(p.safe(2*2**30,dict(g,temperature_c=83)))
 def test_empty_retry_bounded(self):
  a={'returncode':0,'stdout':'','stderr':''};b={'returncode':0,'stdout':'CUDA0: '+p.GPU,'stderr':''};it=iter([a,b]);wait=[];r=p.discover('q8',PIN,read=lambda:next(it),sleep=lambda x:wait.append(x));self.assertTrue(r['verified']);self.assertEqual(wait,[3]);self.assertEqual(len(r['attempts']),2)
if __name__=='__main__':unittest.main()