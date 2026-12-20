"""New independent reference checks; not the historical test suite or R13 simulator."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import inf
import unittest


def policy_probability(calibration, k, observed, *, smoothed=True):
    """Probability of adverse decision for a single fixed score.

    None means the calibration run is blocked. Exact fractions are used for ties.
    The random draw, if consumed by a caller, must be independent of score assignment.
    """
    if not calibration or not 1 <= k <= len(calibration):
        raise ValueError("k must be a one-based calibration rank")
    threshold = sorted(calibration)[k - 1]
    if threshold == inf:
        return None
    if observed > threshold:
        return F(1)
    if observed < threshold or not smoothed:
        return F(0)
    above = sum(x > threshold for x in calibration)
    equal = calibration.count(threshold)
    return F(len(calibration) + 1 - k - above, 1 + equal)


def exchangeable_risk(scores, k, *, smoothed=True):
    """Hold out each index once; conditional on the fixed augmented multiset."""
    outcomes = [
        policy_probability(scores[:i] + scores[i + 1:], k, s, smoothed=smoothed)
        for i, s in enumerate(scores)
    ]
    open_runs = [x for x in outcomes if x is not None]
    adverse_mass = sum(open_runs, F(0))
    return adverse_mass / len(outcomes), (
        adverse_mass / len(open_runs) if open_runs else None
    )


class ReferenceChecks(unittest.TestCase):
    def test_exact_tie_at_both_ends(self):
        for k, expected in [(1, F(4, 5)), (4, F(1, 5))]:
            self.assertEqual(policy_probability([0]*4, k, 0), expected)
            self.assertEqual(policy_probability([0]*4, k, 0, smoothed=False), 0)

    def test_maximum_allowed_early_decisions(self):
        for n in range(1, 9):
            for k in range(1, n+1):
                calibration = [0]*k + [inf]*(n-k)
                self.assertEqual(policy_probability(calibration, k, inf), 1)
                self.assertIsNone(policy_probability(calibration[1:] + [inf], k, 0))

    def test_arbitrary_finite_ties_by_exhaustive_enumeration(self):
        for n in range(1, 8):
            for scores in combinations_with_replacement((0, 1, 2), n + 1):
                for k in range(1, n + 1):
                    target = F(n+1-k, n+1)
                    self.assertEqual(exchangeable_risk(scores, k), (target, target))
                    self.assertLessEqual(exchangeable_risk(scores, k, smoothed=False)[0], target)

    def test_arbitrary_early_decisions_with_release_gate(self):
        for n in range(1, 8):
            for scores in combinations_with_replacement((0, 1, 2, inf), n + 1):
                for k in range(1, n + 1):
                    target = F(n+1-k, n+1)
                    self.assertLessEqual(exchangeable_risk(scores, k)[0], target)
                    self.assertLessEqual(exchangeable_risk(scores, k, smoothed=False)[0], target)
        self.assertEqual(exchangeable_risk((0, inf), 1), (F(1, 2), F(1)))

    def test_conditional_risk_exceeds_nominal_in_iid_mixture(self):
        # Independent fair draws from {0,+infinity}, n=k=1.
        admitted = [(c, x) for c in (0, inf) for x in (0, inf) if c == 0]
        adverse_mass = sum((policy_probability([c], 1, x) for c, x in admitted), F(0))
        self.assertEqual(adverse_mass / 4, F(3, 8))  # joint P(open and adverse)
        self.assertEqual(adverse_mass / len(admitted), F(3, 4))  # conditional on open

    def test_missingness_selection_can_reverse_probability_effect(self):
        row_a = F(3, 5) - F(1, 2)
        row_b = F(11, 20) - sum([F(1, 2), F(1, 2), F(1)], F(0))/3
        self.assertEqual((row_a + row_b)/2, -F(1, 120))
        self.assertEqual(row_a, F(1, 10))  # complete-interior subset keeps only A


if __name__ == "__main__":
    unittest.main()
