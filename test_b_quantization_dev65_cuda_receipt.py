import copy,unittest
import b_quantization_dev65_cuda_receipt as r
class TestActualAux(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.a=r.p.strict_json(r.output('q4').read_bytes());cls.b=r.p.strict_json(r.output('q8').read_bytes())
 def test_exact(self):
  x=r.compare(self.a,self.b);self.assertEqual(x,r.p.strict_json((r.p.REPO/'evidence/v36_b65_cuda_comparison.json').read_bytes()));self.assertTrue(x['ordered_render_token_hashes_equal']);self.assertFalse(x['inference_dispatched'])
 def test_modified_token(self):
  x=copy.deepcopy(self.b);x['report']['rows'][0]['token_count']+=1
  with self.assertRaises(ValueError):r.verify(x)
 def test_guard_and_scope(self):
  x=copy.deepcopy(self.a);x['metadata']['host_preload_bytes']=0
  with self.assertRaises(ValueError):r.verify(x)
  x=copy.deepcopy(self.a);x['inference_dispatched']=True
  with self.assertRaises(ValueError):r.verify(x)
if __name__=='__main__':unittest.main()