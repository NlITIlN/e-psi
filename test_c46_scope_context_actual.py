import unittest
from c46_scope_context_receipt import *
class C46ActualReceiptTest(unittest.TestCase):
    def test_exact_replay(self):
        r=ART/'reviews'
        expected={'qwen':'410b48747686716a240c7fde528e0cb75733b50b993ce83ac91087c4e6b790cd','deepseek':'644b11b4e86ffeb673730f275d9d7ed4113178543800d2edf1fa4313716d0865'}
        texts={}
        for name,h in expected.items():
            raw=(r/(name+'_final_rendered.jsonl')).read_bytes()
            self.assertEqual(sha(raw),h)
            texts[name]=raw.decode()
        d=evaluate(texts);b=canonical(d)
        self.assertEqual(b,(r/'receipt.json').read_bytes())
        self.assertEqual(sha(b),'320e78cccd3f7829b27b3005b3423d213269e09352895cd4d3d90b484ec314a1')
        self.assertEqual(d['qualifying_votes'],24)
        self.assertEqual(d['pairs']['qwen:deepseek']['field_pairs'],84)
        self.assertEqual(d['pairs']['qwen:deepseek']['field_agree'],84)
        self.assertEqual(d['pairs']['qwen:deepseek']['exact_fields_agree'],12)
        for provider in expected:
            self.assertEqual(d['groups'][provider]['counts']['exact_fields'],12)
            self.assertEqual(d['groups'][provider]['counts']['unique_quote'],11)
        self.assertEqual(d['groups']['studio']['counts']['missing'],12)