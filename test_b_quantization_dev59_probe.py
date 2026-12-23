import copy,unittest
import b_quantization_dev59_probe as p
PIN='d47a8c8e15abb06276cd9bb975cdf1c740908cd33ef4de6ebe2df77ee778cf0a'
class TestEqualizedProbe(unittest.TestCase):
    def test_manifest(self):
        d=p.validate_manifest(PIN);self.assertEqual(d['planned_rows'],12)
        self.assertEqual(sum(a!=b for a,b in zip(d['commands']['q4'],d['commands']['q8'])),1)
        self.assertFalse(d['scientific_acceptance'])
    def test_old_props_pin(self):
        d=p.validate_manifest(PIN);old=p.strict_json(p.OLD_PROPS.read_bytes())
        p.validate_actual_props(old,d)
        for k,v in [('top_k',20),('temperature',0.6),('samplers',[])]:
            obj=copy.deepcopy(old);obj['default_generation_settings']['params'][k]=v
            with self.assertRaises(ValueError):p.validate_actual_props(obj,d)
        obj=copy.deepcopy(old);obj['chat_template']+=' '
        with self.assertRaises(ValueError):p.validate_actual_props(obj,d)
    def test_memory_thresholds(self):
        d=p.validate_manifest(PIN);self.assertEqual(d['minimum_available_gib'],{'q4':6.5,'q8':10.5});self.assertEqual(d['cutoff_gib'],1.5)
    def test_template_identity(self):
        self.assertEqual(p.sha(p.embedded_template(p.ROOT/p.MODELS['q4'][0])),p.TEMPLATE_SHA)
        self.assertNotEqual(p.sha(p.embedded_template(p.ROOT/p.MODELS['q8'][0])),p.TEMPLATE_SHA)
    def test_reject_wrong_manifest(self):
        with self.assertRaises(ValueError):p.validate_manifest('0'*64)
if __name__=='__main__':unittest.main()