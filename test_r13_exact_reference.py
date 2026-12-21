from fractions import Fraction as F
from itertools import product
from math import inf
import unittest

from r13_exact_reference import beta_binomial_pmf, cp_accepts, two_score_risk
from test_epistemic_reference import policy_probability


class R13ReferenceTests(unittest.TestCase):
    def test_cp_zero_failure_sample_size_both_conventions(self):
        for limit, one, two in [(F(1,10),29,36),(F(1,50),149,183),(F(1,100),299,368)]:
            for n, tail in [(one,F(1,20)),(two,F(1,40))]:
                self.assertFalse(cp_accepts(n-1,0,limit,bound="upper",tail=tail))
                self.assertTrue(cp_accepts(n,0,limit,bound="upper",tail=tail))

    def test_cp_lower_and_degenerate_limits(self):
        self.assertFalse(cp_accepts(4,4,F(1,2),bound="lower"))
        self.assertTrue(cp_accepts(5,5,F(1,2),bound="lower"))
        self.assertTrue(cp_accepts(1,1,1,bound="upper"))
        self.assertTrue(cp_accepts(1,0,0,bound="lower"))
        self.assertFalse(cp_accepts(1,1,0,bound="upper"))
        self.assertFalse(cp_accepts(1,0,1,bound="lower"))
        with self.assertRaises(ValueError):
            cp_accepts(0,0,1,bound="upper")

    def test_cp_exact_equality_on_both_bounds(self):
        self.assertTrue(cp_accepts(2,0,F(3,4),bound="upper",tail=F(1,16)))
        self.assertTrue(cp_accepts(2,2,F(1,4),bound="lower",tail=F(1,16)))

    def test_beta_binomial_uniform_predictive_and_asymmetric_fixture(self):
        for n in range(12):
            self.assertEqual([beta_binomial_pmf(n,x,1,1) for x in range(n+1)],
                             [F(1,n+1)]*(n+1))
        self.assertEqual([beta_binomial_pmf(2,x,2,3) for x in range(3)],
                         [F(2,5), F(2,5), F(1,5)])
        for n in range(12):
            dist = [beta_binomial_pmf(n,x,F(1,2),F(3,2)) for x in range(n+1)]
            self.assertEqual(sum(dist), 1)
            self.assertEqual(sum(x*d for x,d in enumerate(dist)), F(n,4))

    def test_joint_and_conditional_not_interchangeable(self):
        for smooth, expected in [(False,(F(1,2),F(1,4),F(1,2))),
                                 (True,(F(1,2),F(3,8),F(3,4)))]:
            self.assertEqual(two_score_risk(1,1,F(1,2),F(1,2),smoothed=smooth), expected)
        self.assertEqual(two_score_risk(8,2,1,1,smoothed=True),(0,0,None))

    def test_aggregate_formula_agrees_with_ordered_enumeration(self):
        for n in range(1,7):
            for k, smooth, p, q in product(range(1,n+1), (False,True),
                                            (F(0),F(1,3),F(1)), (F(1,5),F(2,3))):
                release = joint = F(0)
                for scores in product((0,inf), repeat=n):
                    mass = F(1)
                    for x in scores:
                        mass *= p if x == inf else 1-p
                    pred = policy_probability(list(scores),k,0,smoothed=smooth)
                    if pred is not None:
                        release += mass
                        joint += mass*(q+(1-q)*pred)
                self.assertEqual(two_score_risk(n,k,p,q,smoothed=smooth),
                                 (release,joint,joint/release if release else None))


if __name__ == "__main__":
    unittest.main()
