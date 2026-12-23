import copy,unittest
import b_quantization_dev59_probe_receipt as r
class TestReceipt(unittest.TestCase):
    def setUp(self):self.q4=r.strict_json(r.output('q4').read_bytes())
    def test_actual_q4(self):
        self.assertTrue(r.verify(self.q4));self.assertEqual(self.q4['historical_count_matches'],12)
        self.assertFalse(self.q4['inference_dispatched'])
    def test_row_binding(self):
        a=copy.deepcopy(self.q4);a['report']['rows'][0]['dispatch_id']='0'*32
        with self.assertRaises(ValueError):r.verify(a)
    def test_count_replay(self):
        a=copy.deepcopy(self.q4);a['report']['rows'][0]['token_count']+=1
        with self.assertRaises(ValueError):r.verify(a)
    def test_missing_not_ready(self):
        a=copy.deepcopy(self.q4);a['tag']='q8';a['metadata']['tag']='q8';a['metadata']['model_sha256']=r.MODELS['q8'][1]
        a['metadata']['command']=r.validate_manifest(r.PIN)['commands']['q8'];a['metadata']['preload_memory_bytes']=11*2**30
        a['report']['tag']='q8';a['report']['rows']=[];a['report']['observed']=0;a['report']['error']='not run'
        a['probe_pass']=False;a['historical_count_matches']=0
        self.assertFalse(r.compare(self.q4,a)['eligible_for_separate_generation_preregistration'])
    def test_q4_not_q8(self):
        with self.assertRaises(ValueError):r.compare(self.q4,self.q4)
if __name__=='__main__':unittest.main()