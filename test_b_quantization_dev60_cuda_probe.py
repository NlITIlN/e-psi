import unittest
import b_quantization_dev60_cuda_probe as p
PIN='b1d109560636aca1c7a928c609dbc234e21a5547a857e882f556279c0c0f3a77'
class TestCudaPlan(unittest.TestCase):
    def test_manifest(self):
        d=p.validate(PIN);a,b=d['commands']['q4'],d['commands']['q8']
        self.assertEqual(sum(x!=y for x,y in zip(a,b)),1)
        self.assertEqual(a[a.index('-ngl')+1],'12')
        self.assertEqual(a[a.index('--fit')+1],'off')
        self.assertEqual(a[a.index('--device')+1],'CUDA0')
        self.assertFalse(d['scientific_acceptance'])
    def test_gate(self):
        g={'free_mib':5400,'utilization_percent':5}
        self.assertTrue(p.gate(p.HOST_PRELOAD,g))
        self.assertFalse(p.gate(p.HOST_PRELOAD-1,g))
        self.assertFalse(p.gate(p.HOST_PRELOAD,dict(g,free_mib=5399)))
        self.assertFalse(p.gate(p.HOST_PRELOAD,dict(g,utilization_percent=6)))
    def test_stop(self):
        g={'free_mib':1536}
        self.assertTrue(p.safe(p.HOST_CUTOFF,g))
        self.assertFalse(p.safe(p.HOST_CUTOFF-1,g))
        self.assertFalse(p.safe(p.HOST_CUTOFF,dict(g,free_mib=1535)))
    def test_wrong_pin(self):
        with self.assertRaises(ValueError):p.validate('0'*64)
if __name__=='__main__':unittest.main()