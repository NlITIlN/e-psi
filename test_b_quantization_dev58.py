import unittest
import b_quantization_dev58_plan as p
import b_quantization_dev58_receipt as r
class TestPrecision(unittest.TestCase):
    def test_manifest(self):
        m=p.build();self.assertEqual(m,p.strict_json(p.PATH.read_bytes()));self.assertEqual(m['planned'],12);self.assertEqual(sum(a!=b for a,b in zip(m['q4_command'],m['q8_command'])),1)
    def test_missing_not_imputed(self):
        m,base,plan,keys=r.inputs();d=r.comparison(base,plan,keys,{})
        self.assertEqual(len(d['rows']),12);self.assertTrue(all(x['q8']['required_match'] is None and x['raw_equal'] is None for x in d['rows']));self.assertFalse(d['imputed'])
    def test_same_wire(self):
        m,base,plan,keys=r.inputs();d=r.comparison(base,plan,keys,{x['dispatch_id']:x['parsed'] for x in base['rows']});self.assertTrue(all(x['semantic_equal'] and x['raw_equal'] for x in d['rows']))
    @unittest.skipUnless(r.RECEIPT.exists(),'actual Q8 pending')
    def test_actual(self):
        d=p.strict_json(r.RECEIPT.read_bytes());self.assertEqual(r.replay(d),d['comparison']);self.assertEqual(d['observed']+len(d['missing']),12)
if __name__=='__main__':unittest.main()
