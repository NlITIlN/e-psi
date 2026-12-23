import unittest
from c44_live_receipt import inputs,replay,read,PATH,blind,PROVIDERS
from c44_live_plan import ART
from b_runner_dev01 import sha
class C44Receipt(unittest.TestCase):
    def test_exact_wire_and_blinding(self):
        v=inputs();d=replay(read(PATH),v)
        self.assertEqual(sum(x['qualified'] for x in d['counts'].values()),16)
        p=blind(d,v);m=read(ART/'blind_plan.json')
        self.assertEqual(m['raw_receipt_sha256'],sha(PATH.read_bytes()))
        for provider in PROVIDERS:
            r=p[provider];self.assertEqual(r['expected_slots'],64)
            self.assertEqual(r['raw'],(ART/(provider+'_c44.txt')).read_bytes())
            self.assertEqual(m['provider'][provider]['sha256'],sha(r['raw']))
            self.assertNotIn(b'"polarity"',r['raw']);self.assertNotIn(b'"dispatch_id"',r['raw'])
            self.assertNotIn(b'"z":',r['raw']);self.assertNotIn(b'"u":',r['raw'])
        self.assertFalse(d['scientific_acceptance'])