import unittest
from fractions import Fraction as F
from a019_loc_bilingual_source_intake import verify_receipts,verify_original_bytes,lower_bound_witness,ROOT
class A019LocBilingualSourceIntake(unittest.TestCase):
    def test_receipt_pins_and_candidate_binding(self):
        d,s=verify_receipts()
        self.assertEqual(d['family_count'],1)
        self.assertEqual(s['candidate']['root'],ROOT)
        self.assertEqual(len(d['sources']),2)
        self.assertNotEqual(d['sources'][0]['sha256'],d['sources'][1]['sha256'])
    def test_known_prior_not_admission(self):
        d,s=verify_receipts()
        self.assertFalse(s['combined']['excluded'])
        self.assertFalse(s['combined']['independence_verified'])
        self.assertFalse(s['combined']['admitted'])
        self.assertFalse(d['model_dispatch'])
    def test_raw_tamper_rejected(self):
        d,_=verify_receipts()
        with self.assertRaises(ValueError):verify_original_bytes(b'wrong source',d['sources'][0])
    def test_lower_bounds_compatible(self):
        self.assertEqual(lower_bound_witness(),(F('180.26'),F('181')))
