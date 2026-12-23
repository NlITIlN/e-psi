import copy,unittest
import c_blind_packet_seen_dev52 as r
from b_runner_dev01 import strict_json
class PacketSeenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt=strict_json(r.PATH.read_bytes())
        cls.built=r.build()
    def test_receipt(self):
        self.assertEqual(self.receipt,self.built)
        self.assertEqual(len(self.receipt['packets']),9)
        self.assertFalse(any(x['already_in_enumerated_normalized_hashes'] for x in self.receipt['packets']))
    def test_all_nine(self):
        for x in self.receipt['packets']:
            c=dict(root='unknown_external_root',aliases=[],source_urls=[],source_text=r.at(x['path']).decode(),template_ids=['unrelated_template'],template_skeleton='unrelated skeleton',lineage_reviewed=True)
            out=r.evaluate(c,{'blocks':self.receipt['blocks']})
            self.assertTrue(out['excluded']);self.assertEqual(set(out['collisions']),set(x['roots']))
    def test_unknown_not_admitted(self):
        c=dict(root='novel_unknown',aliases=[],source_urls=[],source_text='novel unrelated value',template_ids=['unrelated_template'],template_skeleton='unrelated skeleton',lineage_reviewed=True)
        s=r.packet_screen(c,self.receipt)
        self.assertFalse(s['excluded']);self.assertFalse(s['admitted']);self.assertFalse(s['independence_verified'])
    def test_tamper(self):
        x=copy.deepcopy(self.receipt);x['packets'][0]['sha256']='bad'
        with self.assertRaises(ValueError):r.packet_screen({},x)
if __name__=='__main__':unittest.main()
