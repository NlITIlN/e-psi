import unittest
from hashlib import sha256
from reviewer_dev32 import checks,verify_raw_span
class ReviewerDev32(unittest.TestCase):
    def test_conditional_independence_not_marginal(self):
        d=checks();self.assertEqual(d["conditional_independence"]["true_union"],"17/25")
        self.assertEqual(d["conditional_independence"]["marginal_noisy_or"],"21/25")
        self.assertIsNone(d["refusal_as_category"]["conditional_mixture"])
        self.assertEqual(d["refusal_as_category"]["incorrect_refusal_as_B_tv"],"0")
    def test_exact_bytes_and_offsets(self):
        raw=b'\xef\xbb\xbf12 L';h=sha256(raw).hexdigest()
        self.assertTrue(verify_raw_span(raw,h,1,5,'12 L'))
        with self.assertRaises(ValueError):verify_raw_span(raw,h,0,4,'12 L')
        with self.assertRaises(ValueError):verify_raw_span(b'12 L',h,0,4,'12 L')
        with self.assertRaises(ValueError):verify_raw_span(b'\xff',sha256(b'\xff').hexdigest(),0,1,'x')
