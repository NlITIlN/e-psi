import unittest
import b_quantization_dev61_cuda_probe as p
PIN='77fd413b98877e332da5fdca2eda80a8d8763d5290f43ff69d4739ece20dc8c3'
class TestDeviceDiscovery(unittest.TestCase):
    def run_seq(self,items):
        it=iter(items);s=[]
        d=p.discover('q8',PIN,read=lambda:next(it),sleep=lambda n:s.append(n))
        return d,s
    def test_empty_then_exact(self):
        a={'returncode':0,'stdout':'','stderr':''};b={'returncode':0,'stdout':'Available devices:\n  CUDA0: '+p.GPU+' (6143 MiB)\n','stderr':''}
        d,s=self.run_seq([a,b]);self.assertTrue(d['verified']);self.assertEqual(d['attempts'],[a,b]);self.assertEqual(s,[3])
    def test_two_empty_stop(self):
        a={'returncode':0,'stdout':'','stderr':''};d,s=self.run_seq([a,a]);self.assertFalse(d['verified']);self.assertEqual(len(d['attempts']),2);self.assertEqual(s,[3])
    def test_nonempty_wrong_device_stop(self):
        a={'returncode':0,'stdout':'CPU only','stderr':''};d,s=self.run_seq([a]);self.assertFalse(d['verified']);self.assertEqual(s,[])
    def test_nonzero_stop(self):
        a={'returncode':1,'stdout':'','stderr':''};d,s=self.run_seq([a]);self.assertFalse(d['verified']);self.assertEqual(s,[])
    def test_identical_commands_and_gates(self):
        d=p.validate(PIN);old=p.strict_json(p.PREV.read_bytes())
        self.assertEqual(d['commands'],old['commands'])
        self.assertEqual(d['expected_props'],old['expected_props'])
        for k in ('host_preload_bytes','host_cutoff_bytes','gpu_preload_mib','gpu_cutoff_mib','runtime_files','model_hashes'):
            self.assertEqual(d[k],old[k])
if __name__=='__main__':unittest.main()