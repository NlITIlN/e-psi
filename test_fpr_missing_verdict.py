from fractions import Fraction as F
import unittest

from r13_exact_reference import cp_accepts, fpr_missing_verdict_sensitivity as sensitivity


class MissingVerdictReference(unittest.TestCase):
    def test_release_straddles_and_robust_passes(self):
        for n,k,m,want in [(29,0,1,"unresolved"),(179,10,1,"robust_pass"),
                           (179,11,1,"unresolved"),(45,0,1,"unresolved"),
                           (46,0,1,"robust_pass"),(179,12,1,"criterion_not_met")]:
            self.assertEqual(sensitivity(n,k,m,F(1,10)),want)

    def test_no_missing_reduces_to_original_gate(self):
        for n,k in [(28,0),(29,0),(179,11),(179,12)]:
            want = "robust_pass" if cp_accepts(n,k,F(1,10),bound="upper") else "criterion_not_met"
            self.assertEqual(sensitivity(n,k,0,F(1,10)),want)

    def test_reject_inconsistent_counts(self):
        for n,k,m in [(0,0,0),(1,1,1),(29,-1,1),(29,1,-1),(29,True,0)]:
            with self.assertRaises(ValueError):
                sensitivity(n,k,m,F(1,10))
