"""Exact source-content vs world-claim diagnostic. No production semantic parser."""
import unittest
from annotation_consistency_reference import ClaimState as S

def exact_literal_state(claim_kind, complete, source_state):
    # This fixture declares scalar facts; it is not a general closed-world rule.
    if claim_kind not in {"world", "literal_source"} or type(complete) is not bool or source_state not in {"silent", "positive", "negative"}:
        raise ValueError("outside exact fixture domain")
    if source_state == "positive":
        return S.SUPPORTED
    if claim_kind == "world":
        return S.CONTRADICTED if source_state == "negative" else S.UNRESOLVED
    # The claim is that the entire dossier contains an exact positive sentence.
    # An excerpt can omit it even if the visible excerpt includes its negation.
    return S.CONTRADICTED if complete else S.UNRESOLVED

class SourceAttributionTests(unittest.TestCase):
    def test_world_silence_not_contradiction_even_complete(self):
        for complete in (False, True):
            self.assertEqual(exact_literal_state("world", complete, "silent"), S.UNRESOLVED)
            self.assertEqual(exact_literal_state("world", complete, "positive"), S.SUPPORTED)
            self.assertEqual(exact_literal_state("world", complete, "negative"), S.CONTRADICTED)

    def test_complete_text_literal_claim(self):
        self.assertEqual(exact_literal_state("literal_source", True, "silent"), S.CONTRADICTED)
        self.assertEqual(exact_literal_state("literal_source", True, "positive"), S.SUPPORTED)
        self.assertEqual(exact_literal_state("literal_source", True, "negative"), S.CONTRADICTED)

    def test_excerpt_not_complete_text(self):
        self.assertEqual(exact_literal_state("literal_source", False, "silent"), S.UNRESOLVED)
        self.assertEqual(exact_literal_state("literal_source", False, "positive"), S.SUPPORTED)
        self.assertEqual(exact_literal_state("literal_source", False, "negative"), S.UNRESOLVED)

    def test_fail_closed(self):
        for args in (("general", True, "silent"), ("world", 1, "silent"), ("world", False, "mixed")):
            with self.assertRaises(ValueError):
                exact_literal_state(*args)
