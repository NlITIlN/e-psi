"""Exact synthetic checks for §§1.1, 6.1 and 6.4; not the historical runner."""
from fractions import Fraction as F
from itertools import product
import unittest


def distance(p, q):
    return sum((abs(a - b) for a, b in zip(p, q, strict=True)), F(0)) / 2


def mixture(rows, weights):
    return tuple(sum(w * x for w, x in zip(weights, column, strict=True))
                 for column in zip(*rows, strict=True))


def mean_path(values):
    return sum(abs(a - b) for a, b in zip(values, values[1:])) / F(len(values) - 1)


class DistributionShiftReference(unittest.TestCase):
    def test_exact_bayes_envelope_on_shared_finite_support(self):
        rows = [tuple(F(x, 4) for x in (a, b, 4 - a - b))
                for a in range(5) for b in range(5 - a)]
        rules = tuple(product((0, 1), repeat=3))
        for p, q in product(rows, repeat=2):
            best_ba = max(sum((q[i] if label else p[i])
                              for i, label in enumerate(rule)) / 2 for rule in rules)
            tv = distance(p, q)
            self.assertTrue(0 <= tv <= 1)
            self.assertEqual(best_ba, (1 + tv) / 2)

    def test_valid_answer_pooling_changes_planned_cell_weights(self):
        rows = ((F(1), F(0)), (F(0), F(1)))
        reference = (F(1, 2), F(1, 2))
        planned = mixture(rows, reference)
        pooled = mixture(rows, (F(9, 10), F(1, 10)))
        self.assertEqual(distance(planned, reference), 0)
        self.assertEqual(distance(pooled, reference), F(2, 5))

    def test_empty_positive_weight_cell_does_not_identify_static_shift(self):
        # Two compatible latent conditional rows for the unobserved cell.
        known = (F(1), F(0))
        weights = (F(1, 2), F(1, 2))
        reference = weights
        self.assertEqual({distance(mixture((known, candidate), weights), reference)
                          for candidate in (known, known[::-1])}, {F(0), F(1, 2)})

    def test_shared_missing_turns_require_joint_path_bounds(self):
        first = (0, 0, 1)
        trajectories = [(0, a, b) for a, b in product((0, 1), repeat=2)]
        contrasts = [tuple(F(x + y, 2) for x, y in zip(first, second))
                     for second in trajectories]
        joint = [mean_path(row) for row in contrasts]
        self.assertEqual(joint, [F(1, 4), F(1, 2), F(1, 4), F(1, 2)])
        per_edge = [[abs(row[i] - row[i - 1]) for row in contrasts]
                    for i in (1, 2)]
        self.assertEqual((min(joint), max(joint)), (F(1, 4), F(1, 2)))
        self.assertEqual((sum(map(min, per_edge)) / 2, sum(map(max, per_edge)) / 2),
                         (F(0), F(3, 4)))
        individual = [(mean_path(first) + mean_path(second)) / 2
                      for second in trajectories]
        self.assertEqual((min(individual), max(individual)), (F(1, 4), F(3, 4)))
        self.assertEqual(mean_path(first), F(1, 2))  # survivor-only, not the estimand

    def test_aggregate_path_can_cancel_individual_motion(self):
        first, second = (0, 1), (1, 0)
        aggregate = tuple(F(x + y, 2) for x, y in zip(first, second))
        self.assertEqual(mean_path(aggregate), 0)
        self.assertEqual((mean_path(first) + mean_path(second)) / 2, 1)
