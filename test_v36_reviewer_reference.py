"""Finite exact arithmetic checks; neither is an empirical acceptance test."""
from fractions import Fraction as F
from itertools import product
import unittest


class ReviewerReference(unittest.TestCase):
    def test_exact_ols_upper_slack_on_valid_rows(self):
        scale = 4
        rows = [(i, j, scale - i - j) for i in range(scale + 1)
                for j in range(scale + 1 - i)]
        cells = tuple(product(range(3), repeat=2))
        checks = 0
        for b in rows:
            h = {(i, j): scale * (i == j) - b[j] for i, j in cells}
            denom = sum(v * v for v in h.values())
            for p in product(rows, repeat=3):
                numerator = sum((p[i][j] - b[j]) * h[i, j] for i, j in cells)
                slack = sum(p[i][j] * (scale - b[i] + b[j])
                            for i, j in cells if i != j)
                self.assertEqual(denom - numerator, slack)
                self.assertGreaterEqual(slack, 0)
                checks += 1
        self.assertEqual(checks, 50_625)

    def test_nominal_alpha_pooling_can_hide_rare_field_disagreement(self):
        def alpha(rows):
            n = 2 * len(rows)
            count_ones = sum(map(sum, rows))
            observed = F(sum(a != b for a, b in rows), len(rows))
            expected = F(2 * count_ones * (n - count_ones), n * (n - 1))
            return 1 - observed / expected

        common = [(0, 0)] * 9 + [(1, 1)] * 9
        rare = [(0, 1)] * 2
        self.assertEqual(alpha(common), 1)
        self.assertEqual(alpha(common + rare), F(161, 200))
        self.assertEqual(alpha(rare), -F(1, 2))
        self.assertGreaterEqual(alpha(common + rare), F(3, 4))
        self.assertLess(alpha(rare), F(3, 4))

    def test_task_a_multiclass_and_triage_reverse_model_ranking(self):
        def score(matrix):
            supports = list(map(sum, matrix))
            if min(supports) == 0:
                return None
            macro = sum(F(matrix[i][i], supports[i]) for i in range(4)) / 4
            specificity = F(matrix[0][0], supports[0])
            sensitivity = F(sum(sum(row[1:]) for row in matrix[1:]), sum(supports[1:]))
            return macro, (specificity + sensitivity) / 2

        a = ((2, 0, 0, 0), (0, 2, 0, 0), (0, 2, 0, 0), (0, 2, 0, 0))
        b = ((1, 1, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2))
        self.assertEqual(score(a), (F(1, 2), F(1)))
        self.assertEqual(score(b), (F(7, 8), F(3, 4)))
        self.assertIsNone(score(b[:-1] + ((0, 0, 0, 0),)))
