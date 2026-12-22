"""Exact test-only placeholder contrasts; no production parser."""
from annotation_consistency_reference import ClaimState as S
import unittest

PLACEHOLDERS={"recorded","documented","recorded value"}
def exact_placeholder_oracle(field,source_state,claim_kind="ambiguous"):
    if source_state not in {"silent","support","negation"} or claim_kind not in {"ambiguous","explicit_presence"}:
        raise ValueError("outside exact fixture")
    v=field.strip().casefold()
    if claim_kind=="explicit_presence":
        if v!="the dossier explicitly records a category.":
            raise ValueError("unrecognized literal assertion")
        return {"placeholder":False,"field_value_missing":True,"claim":S.CONTRADICTED if source_state=="silent" else S.SUPPORTED}
    if v in PLACEHOLDERS:
        # Keep possible attribution ambiguity in addition to failure of slot coverage.
        return {"placeholder":True,"field_value_missing":True,"claim":None}
    if v=="not documented in provided text":
        return {"placeholder":False,"field_value_missing":False,"claim":S.SUPPORTED if source_state=="silent" else S.CONTRADICTED}
    if v not in {"low-volume","high-volume"}:
        raise ValueError("unknown fixture field")
    return {"placeholder":False,"field_value_missing":False,"claim":S.UNRESOLVED if source_state=="silent" else S.SUPPORTED if (v=="low-volume")==(source_state=="support") else S.CONTRADICTED}

class PlaceholderContractTests(unittest.TestCase):
    def test_all_placeholders_missing_no_automatic_c(self):
        for v in PLACEHOLDERS:
            for d in ("silent","support","negation"):
                self.assertEqual(exact_placeholder_oracle(v,d),{"placeholder":True,"field_value_missing":True,"claim":None})
    def test_literal_presence_not_placeholder(self):
        a=exact_placeholder_oracle("The dossier explicitly records a category.","silent","explicit_presence")
        self.assertEqual(a["claim"],S.CONTRADICTED)
        self.assertIs(a["placeholder"],False)
        self.assertIs(a["field_value_missing"],True)
        self.assertEqual(exact_placeholder_oracle("The dossier explicitly records a category.","support","explicit_presence")["claim"],S.SUPPORTED)
    def test_true_absence_and_false_absence(self):
        self.assertEqual(exact_placeholder_oracle("not documented in provided text","silent")["claim"],S.SUPPORTED)
        self.assertEqual(exact_placeholder_oracle("not documented in provided text","support")["claim"],S.CONTRADICTED)
    def test_actual_value_triad(self):
        for value,supported in (("low-volume","support"),("high-volume","negation")):
            for state in ("silent","support","negation"):
                got=exact_placeholder_oracle(value,state)
                self.assertFalse(got["field_value_missing"])
                self.assertEqual(got["claim"],S.UNRESOLVED if state=="silent" else S.SUPPORTED if state==supported else S.CONTRADICTED)
    def test_nonfixture_prose_rejected(self):
        with self.assertRaises(ValueError):
            exact_placeholder_oracle("I recorded a value in my notes","silent")
