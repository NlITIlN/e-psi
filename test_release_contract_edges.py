"""Synthetic release-contract discriminators, not historical T01–T22."""
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest

from r13_exact_reference import cp_accepts, fpr_missing_verdict_sensitivity


def repeated_pass_at_boundary(looks, cap, alpha=F(1,20)):
    """Exact probability of a first fixed-n pass at any specified look."""
    cap = F(cap)
    looks = sorted(set(looks))
    if not looks or min(looks) < 1 or not 0 < cap < 1:
        raise ValueError("invalid looks or cap")
    a,b = cap.numerator,cap.denominator
    paths = [1]
    for n in range(1,looks[-1]+1):
        next_paths = [0]*(n+1)
        for k,mass in enumerate(paths):
            next_paths[k] += mass*(b-a)
            next_paths[k+1] += mass*a
        if n in looks:
            for k in range(n+1):
                if not cp_accepts(n,k,cap,bound="upper",tail=alpha):
                    break
                next_paths[k] = 0
        paths = next_paths
    return 1-F(sum(paths),b**looks[-1])


def macro_recall_fixed(matrix):
    """Fixed labels; a missing required true class is unresolved."""
    if not matrix or any(len(row)!=len(matrix) for row in matrix):
        raise ValueError("invalid confusion matrix")
    if any(type(x) is not int or x < 0 for row in matrix for x in row):
        raise ValueError("invalid confusion count")
    if any(sum(row)==0 for row in matrix):
        return None
    return sum(F(row[i],sum(row)) for i,row in enumerate(matrix))/len(matrix)


class ReleaseContractEdges(unittest.TestCase):
    def test_two_looks_against_independent_inclusion_exclusion(self):
        p = F(1,10)
        solo29 = (1-p)**29
        solo46 = (1-p)**46 + 46*p*(1-p)**45
        both = solo29*((1-p)**17+17*p*(1-p)**16)
        self.assertEqual(repeated_pass_at_boundary([29],p),solo29)
        self.assertEqual(repeated_pass_at_boundary([46],p),solo46)
        self.assertEqual(repeated_pass_at_boundary([29,46],p),solo29+solo46-both)
        self.assertTrue(F(72,1000)<solo29+solo46-both<F(73,1000))

    def test_daily_peeking_not_a_fixed_n_certification(self):
        p = F(1,10)
        expected = sum(comb(179,k)*p**k*(1-p)**(179-k) for k in range(12))
        self.assertEqual(repeated_pass_at_boundary([179],p),expected)
        every = repeated_pass_at_boundary(range(1,180),p)
        self.assertTrue(F(160,1000)<every<F(161,1000))
        self.assertLess(expected,F(1,20))

    def test_adverse_missingness_cannot_add_a_robust_pass(self):
        # Exhaustive visibility of each verdict, allowing it to depend on outcome.
        # n=6 and cap=1/2 have both passing and failing completed paths.
        for flags in product((0,1),repeat=6):
            full = cp_accepts(6,sum(flags),F(1,2),bound="upper")
            for hidden in product((0,1),repeat=6):
                k = sum(x for x,h in zip(flags,hidden) if not h)
                status = fpr_missing_verdict_sensitivity(6,k,sum(hidden),F(1,2))
                self.assertFalse(status=="robust_pass" and not full)
                self.assertFalse(status=="criterion_not_met" and full)

    def test_task_a_collapsed_triage_is_not_four_way_recall(self):
        m = [[100,0,0,0],[0,100,0,0],[0,100,0,0],[0,100,0,0]]
        self.assertEqual(macro_recall_fixed(m),F(1,2))
        binary = [[m[0][0],sum(m[0][1:])],
                  [sum(r[0] for r in m[1:]),sum(sum(r[1:]) for r in m[1:])]]
        self.assertEqual(macro_recall_fixed(binary),1)
        self.assertEqual(binary[0][1],0)

    def test_absent_required_class_makes_macro_unresolved(self):
        self.assertIsNone(macro_recall_fixed([[8,0],[0,0]]))
        self.assertEqual(macro_recall_fixed([[8,0],[2,0]]),F(1,2))
