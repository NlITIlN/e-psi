import copy,unittest
import b_quantization_dev66_cuda_receipt as r
import b_quantization_dev66_matched_metrics as m
class Dev66Actual(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.d=r.load_json(r.OUT)
 def test_actual_replay(self):
  r.replay(self.d);s=self.d['summary'];self.assertEqual((s['both_qualified'],s['raw_equal'],s['mode_equal']),(12,5,8));self.assertEqual((s['arms']['q4']['counts']['strict'],s['arms']['q8']['counts']['strict']),(4,5));self.assertEqual((s['arms']['q4']['counts']['identification_correct'],s['arms']['q8']['counts']['identification_correct']),(12,8));self.assertFalse(s['scientific_acceptance'])
 def test_paired_numeric_denominator(self):
  d=m.build();self.assertEqual(d,r.load_json(m.PATH));self.assertEqual((d['paired_numeric_identified_count'],d['q4_exact_mae'],d['q8_exact_mae']),(4,'17/120','1/6'));self.assertEqual((d['q4_grid_mae'],d['q8_grid_mae']),('1/8','3/20'));self.assertEqual(d['only_q8_strict'],1)
 def test_historical_q4_raw(self):
  b=r.b45;old=next(v for v in b.replay(b.read(b.PATH))['runs'] if v['metadata']['model']=='8b');a={v['dispatch_id']:v['parsed']['text'] for v in old['rows']};q4={v['dispatch_id']:v['parsed']['text'] for v in self.d['arms'][1]['report']['rows']};self.assertEqual(a,q4)
 def test_tamper(self):
  d=copy.deepcopy(self.d);d['arms'][0]['rows'][0]['http']['sha256']='0'*64
  with self.assertRaises(ValueError):r.replay(d)
 def test_not_qualified_not_zero(self):
  o=r.b45.outcome(None,{'exact':'2/3','grid':'0.65'});self.assertIsNone(o['required_match']);self.assertIsNone(o['abs_exact'])
if __name__=='__main__':unittest.main()