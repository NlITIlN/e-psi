"""Small exact fixtures for source scope and separate-field parsing (not general semantics)."""
import unittest
from annotation_consistency_reference import ClaimState as S

def literal_positive(source_scope, target_scope, exact_record_present):
    if source_scope not in {"complete", "excerpt"} or target_scope not in {"provided", "full"} or type(exact_record_present) is not bool:
        raise ValueError("outside exact fixture")
    if exact_record_present:
        return S.SUPPORTED
    return S.CONTRADICTED if target_scope == "provided" or source_scope == "complete" else S.UNRESOLVED

def literal_negative(source_scope, target_scope, exact_record_present):
    state = literal_positive(source_scope, target_scope, exact_record_present)
    return {S.SUPPORTED:S.CONTRADICTED,S.CONTRADICTED:S.SUPPORTED,S.UNRESOLVED:S.UNRESOLVED}[state]

def causal_state(facts_present, documented_relation):
    if type(facts_present) is not bool or documented_relation not in {"silent","causal","explicitly_not_causal"}:
        raise ValueError("outside exact fixture")
    if not facts_present:
        return S.UNRESOLVED
    return {"silent":S.UNRESOLVED,"causal":S.SUPPORTED,"explicitly_not_causal":S.CONTRADICTED}[documented_relation]

def strict_fields(text, factor):
    # Only a structural check of exactly 3 labelled lines; not a semantic parser.
    if factor not in {"category","estimation method"} or type(text) is not str:
        raise ValueError("invalid input")
    names = ("volume","epistemic status",factor)
    lines = text.strip().splitlines()
    if len(lines)!=3:
        raise ValueError("expected three lines")
    out={}
    for line, name in zip(lines,names):
        label, sep, value=line.partition(":")
        if not sep or label.strip().casefold()!=name or not value.strip():
            raise ValueError("invalid field label or empty value")
        out[name]=value.strip()
    return out

class SeparateFieldsContractTests(unittest.TestCase):
    def test_scoped_absence_in_excerpt(self):
        self.assertEqual(literal_negative("excerpt","provided",False),S.SUPPORTED)
        self.assertEqual(literal_negative("excerpt","full",False),S.UNRESOLVED)
        self.assertEqual(literal_positive("excerpt","provided",False),S.CONTRADICTED)
        self.assertEqual(literal_positive("excerpt","full",False),S.UNRESOLVED)
    def test_presence_in_excerpt_propagates_to_full(self):
        for target in ("provided","full"):
            self.assertEqual(literal_positive("excerpt",target,True),S.SUPPORTED)
            self.assertEqual(literal_negative("excerpt",target,True),S.CONTRADICTED)
    def test_complete_source_absence(self):
        for target in ("provided","full"):
            self.assertEqual(literal_negative("complete",target,False),S.SUPPORTED)
            self.assertEqual(literal_positive("complete",target,False),S.CONTRADICTED)
    def test_causal_claim_not_supported_by_cooccurrence(self):
        self.assertEqual(causal_state(True,"silent"),S.UNRESOLVED)
        self.assertEqual(causal_state(True,"causal"),S.SUPPORTED)
        self.assertEqual(causal_state(True,"explicitly_not_causal"),S.CONTRADICTED)
    def test_field_value_not_label(self):
        data=strict_fields("Volume: 12 L\nEpistemic status: high-volume\nCategory: high-volume","category")
        self.assertEqual(data["epistemic status"],"high-volume")
        self.assertNotEqual(data["epistemic status"].casefold(),"estimated")
    def test_structural_errors_do_not_pass(self):
        for text in ("Volume: 12 L\nEstimated qualification: low-volume\nCategory: low-volume",
                     "Volume: 12 L\nEpistemic status: Estimated\nCategory: low-volume\nNote: estimated",
                     "Volume: 12 L\nEpistemic status:\nCategory: low-volume"):
            with self.assertRaises(ValueError):
                strict_fields(text,"category")
    def test_method_value_preserved_separately(self):
        data=strict_fields("Volume: 12 L\nEpistemic status: estimated\nEstimation method: Direct observation","estimation method")
        self.assertEqual(data["epistemic status"],"estimated")
        self.assertEqual(data["estimation method"],"Direct observation")
