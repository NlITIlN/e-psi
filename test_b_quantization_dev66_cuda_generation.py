import copy,unittest
import b_quantization_dev66_cuda_generation as d
PIN='c1b71b010b3028fc61af2c4582a69e024af87a3403cdd03a9fda0b2b037197d4'
class TestDev66(unittest.TestCase):
 def test_preregistered_matched(self):
  m=d.validate(PIN);self.assertEqual(m['arm_order'],['q8','q4']);self.assertEqual(len(m['dispatch_ids']),12);self.assertEqual(sum(a!=b for a,b in zip(m['commands']['q8'],m['commands']['q4'])),1);self.assertFalse(m['model_training']);self.assertEqual(m['guards']['host_cutoff_bytes'],int(1.5*2**30))
 def fixture(self):
  module,kind,rows,_,_=d.p.load_rows();row=rows[0];b={'model':row['payload']['model'],'choices':[{'message':{'role':'assistant','content':'Probability: 0.65'},'finish_reason':'stop'}],'usage':{'prompt_tokens':114,'prompt_tokens_details':{'cached_tokens':0}},'timings':{'prompt_n':114,'cache_n':0}};return module,kind,row,b
 def test_wire_no_math_key(self):
  m,k,row,b=self.fixture();self.assertEqual(d.check_wire(row,d.p.canonical(b),114,k,m)['text'],'Probability: 0.65')
  b['choices'][0]['message']['content']='Insufficient information';self.assertEqual(d.check_wire(row,d.p.canonical(b),114,k,m)['status'],'ok')
 def test_fail_closed(self):
  m,k,row,b=self.fixture()
  for field in ('cache','count','grammar','reasoning','finish','model'):
   x=copy.deepcopy(b)
   if field=='cache':x['timings']['cache_n']=1
   elif field=='count':x['usage']['prompt_tokens']=115
   elif field=='grammar':x['choices'][0]['message']['content']='Probability: 0.64'
   elif field=='reasoning':x['choices'][0]['message']['reasoning_content']='hidden'
   elif field=='finish':x['choices'][0]['finish_reason']='length'
   elif field=='model':x['model']='wrong'
   with self.assertRaises(ValueError):d.check_wire(row,d.p.canonical(x),114,k,m)
if __name__=='__main__':unittest.main()