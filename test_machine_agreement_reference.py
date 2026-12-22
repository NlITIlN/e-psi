import unittest
from machine_agreement_reference import alpha,report
class TestMachineAgreement(unittest.TestCase):
    def test_exact_known(self):
        self.assertEqual(alpha([(0,0)]*9+[(1,1)]*9+[(0,1)]*2)['alpha'],'161/200');self.assertEqual(alpha([(0,1)]*2)['alpha'],'-1/2')
    def test_uniform_undefined(self):
        d=alpha([('present',)*3]*2);self.assertIsNone(d['alpha']);self.assertEqual(d['all_available_unanimous'],2);self.assertEqual(d['undefined_reason'],'no_variation')
    def test_missing_not_negative(self):
        d=alpha([('yes','yes',None),('no','no','no'),('yes',None,None)]);self.assertEqual(d['alpha'],'1');self.assertEqual(d['pairable_units'],2);self.assertEqual(d['ratings_missing'],3)
    def test_frozen_records(self):
        d=report();self.assertEqual(d['A004']['x']['units'],22);self.assertEqual(d['A005']['qualifier_including_not_applicable']['units'],19);self.assertEqual(d['C_live']['retained']['units'],64);self.assertEqual(d['C_rubric']['retained']['units'],12);self.assertFalse(d['human_gold'])
    def test_independent_pair_coincidences(self):
        import random
        from machine_agreement_pairs import alpha_pairs
        rng=random.Random(42)
        for i in range(500):
            v=[[rng.choice(['a','b','c',None]) for _ in range(rng.randint(1,5))] for j in range(rng.randint(1,12))]
            self.assertEqual(alpha(v)['alpha'],alpha_pairs(v))
if __name__=='__main__':unittest.main()

