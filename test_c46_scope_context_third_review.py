import unittest
from c46_scope_context_receipt import *

class C46ThirdReviewTest(unittest.TestCase):
 def test_three_review_replay(self):
  r=ART/'reviews'
  pins={'qwen':'410b48747686716a240c7fde528e0cb75733b50b993ce83ac91087c4e6b790cd','deepseek':'644b11b4e86ffeb673730f275d9d7ed4113178543800d2edf1fa4313716d0865','studio':'5aae5059d0eec0e2bdebbcf15d15ce3c7affa0734f7db2d71bbac07a82a7e5fa'}
  texts={}
  for n,h in pins.items():
   raw=(r/(n+'_final_rendered.jsonl')).read_bytes();self.assertEqual(sha(raw),h);texts[n]=raw.decode()
  old=evaluate({n:texts[n] for n in ('qwen','deepseek')})
  self.assertEqual(sha(canonical(old)),'320e78cccd3f7829b27b3005b3423d213269e09352895cd4d3d90b484ec314a1')
  self.assertEqual(canonical(old),(r/'receipt.json').read_bytes())
  d=evaluate(texts);self.assertEqual(sha(canonical(d)),'6076284a0c5d0c3ff2c0e7e9bc41a966833b60d11f6e67442d1bde8ef6f31daf')
  self.assertEqual(canonical(d),(r/'receipt_all_three.json').read_bytes())
  self.assertEqual(d['qualifying_votes'],36)
  for n in pins:
   c=d['groups'][n]['counts'];self.assertEqual(c['valid'],12);self.assertEqual(c['exact_fields'],12);self.assertEqual(c['unique_quote'],11)
  for pair in d['pairs'].values():
   self.assertEqual(pair['field_pairs'],84);self.assertEqual(pair['field_agree'],84);self.assertEqual(pair['exact_fields_agree'],12)
  self.assertFalse(d['human_gold']);self.assertFalse(d['independence_claimed']);self.assertFalse(d['scientific_acceptance'])
if __name__=='__main__':unittest.main()
