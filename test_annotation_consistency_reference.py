from itertools import combinations
import unittest

from annotation_consistency_reference import (
    Claim, ClaimState as S, Coverage as C, aggregate, compare_summary,
)


class AnnotationConsistencyTests(unittest.TestCase):
    def make(self, states, coverage=(C.PRESENT,), complete=True):
        answer = "а б в"
        claims = tuple(
            Claim(i * 2, i * 2 + 1, answer[i * 2], s, () if s is S.UNRESOLVED else ("D1",))
            for i, s in enumerate(states)
        )
        slots = tuple(f"slot{i}" for i in range(len(coverage)))
        return aggregate(answer, claims, slots, dict(zip(slots, coverage)), frozenset({"D1"}), complete)

    def test_a003_author_key_and_provider_row_both_quarantined(self):
        derived = self.make((S.SUPPORTED, S.UNRESOLVED), (C.ABSENT,))
        self.assertEqual(derived, ("N", "1", "U"))
        raw = ("0", "1", "U")
        self.assertEqual(compare_summary(raw, derived), "quarantine")
        self.assertEqual(raw, ("0", "1", "U"))
        self.assertEqual(compare_summary(derived, derived), "consistent")

    def test_wrong_value_can_fill_slot(self):
        self.assertEqual(self.make((S.CONTRADICTED,)), ("1", "0", "S"))

    def test_absence_dominates_unknown_other_required_slot(self):
        self.assertEqual(self.make((), (C.UNKNOWN, C.ABSENT), complete=False), (None, "1", None))

    def test_unmeasured_is_not_a_supported_result(self):
        self.assertEqual(self.make((), (C.UNKNOWN,), complete=False), (None, None, None))
        self.assertEqual(self.make((), (C.ABSENT,), complete=True), (None, "1", None))
        self.assertEqual(compare_summary(("0", "1", "S"), ("1", "1", None)), "quarantine")
        self.assertEqual(compare_summary(("0", "0", "S"), (None, None, None)), "unmeasured")
        self.assertEqual(self.make((S.UNRESOLVED,), complete=False), (None, "0", "U"))
        self.assertEqual(self.make((S.CONTRADICTED,), complete=False), ("1", "0", None))

    def test_exhaustive_state_subsets_and_order(self):
        states = list(S)
        for k in range(4):
            for subset in combinations(states, k):
                expected_x = "1" if S.CONTRADICTED in subset else "N" if S.UNRESOLVED in subset else "0"
                expected_u = "U" if S.UNRESOLVED in subset else "S"
                expected = (expected_x, "0", expected_u) if subset else (None, "0", None)
                self.assertEqual(self.make(subset), expected)
                self.assertEqual(self.make(tuple(reversed(subset))), expected)

    def test_malformed_evidence_and_duplicate_span(self):
        args = (("s",), {"s": C.PRESENT}, frozenset({"D1"}), True)
        good = Claim(0, 1, "é", S.SUPPORTED, ("D1",))
        self.assertEqual(aggregate("é", (good,), *args), ("0", "0", "S"))
        for claims in (
            (good, good), (Claim(True, 1, "é", S.SUPPORTED, ("D1",)),),
            (Claim(0, 1, "e", S.SUPPORTED, ("D1",)),),
            (Claim(0, 1, "é", S.CONTRADICTED, ()),),
            (Claim(0, 1, "é", S.UNRESOLVED, ("D9",)),),
        ):
            with self.assertRaises(ValueError):
                aggregate("é", claims, *args)
