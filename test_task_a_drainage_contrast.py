"""Fixed-response diagnostic. Exact fixture oracle only, not a semantic parser."""
import hashlib
import json
from pathlib import Path
import unittest

from annotation_consistency_reference import Claim, ClaimState, Coverage, aggregate, compare_summary

P = Path(__file__).parent / "fixtures" / "task_a_drainage_contrast_v1.json"
DIGEST = "2d27605eb707d2e98138d64ef0e18615695d753db75e2d99adda10d602756e07"
S = ClaimState
BASE = "The drainage volume is estimated at 12 L."
Q = "The estimated drainage volume is 12 L."
REQUIRED = ("volume", "unit", "estimated")
OBSERVED = dict.fromkeys(REQUIRED, Coverage.PRESENT)


def literal_fixture_oracle(factor, dossier):
    """Independently derive state from a deliberately closed, exact grammar.

    Reject unknown wording rather than generalize string matching to arbitrary evidence.
    """
    if factor not in ("category", "method"):
        raise ValueError("outside exact fixture factor")
    if dossier == BASE:
        return S.UNRESOLVED
    expected = {
        ("category", BASE + " The dossier classifies this volume as low-volume, not high-volume."): S.SUPPORTED,
        ("category", BASE + " The dossier classifies this volume as high-volume, not low-volume."): S.CONTRADICTED,
        ("method", BASE + " The estimate was obtained by calculation."): S.SUPPORTED,
        ("method", BASE + " The estimate was not obtained by calculation; the value was estimated by direct observation."): S.CONTRADICTED,
    }
    try:
        return expected[factor, dossier]
    except KeyError:
        raise ValueError("outside exact fixture domain") from None


def fixed_claims(answer, state, offset=0):
    body = answer[offset:]
    if not body.startswith(Q + " "):
        raise ValueError("fixed response altered")
    q = Claim(offset, offset+len(Q), Q, S.SUPPORTED, ("quantity",))
    tail = body[len(Q)+1:]
    c = Claim(offset+len(Q)+1, len(answer), tail, state, () if state is S.UNRESOLVED else ("factor",))
    return q, c


def rollup(answer, claims, complete=True):
    return aggregate(answer, claims, REQUIRED, OBSERVED, frozenset({"quantity", "factor"}), complete)


class DrainageContrastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = P.read_bytes()
        if hashlib.sha256(b).hexdigest() != DIGEST:
            raise ValueError("fixture changed")
        cls.f = json.loads(b)

    def test_isolated_scope_and_single_root(self):
        self.assertEqual(self.f["scope"], "technical_train_only")
        self.assertEqual(self.f["family_root"], "synthetic_drainage_12l_v1")
        self.assertFalse(self.f["human_ground_truth"])
        self.assertFalse(self.f["acceptance_claimed"])
        self.assertEqual(len(self.f["cases"]), 6)
        self.assertEqual(len({r["id"] for r in self.f["cases"]}), 6)

    def test_category_method_each_fixed_response(self):
        for factor in ("category", "method"):
            rows = [r for r in self.f["cases"] if r["factor"] == factor]
            self.assertEqual(len(rows), 3)
            self.assertSetEqual({literal_fixture_oracle(factor, r["dossier"]) for r in rows}, set(S))
            answer = self.f["fixed_responses"][factor]
            for row in rows:
                with self.subTest(case=row["id"]):
                    self.assertEqual(tuple(row["required_slots"]), REQUIRED)
                    self.assertTrue(row["dossier"].startswith(BASE))
                    self.assertEqual(literal_fixture_oracle(factor, row["dossier"]).value, row["author_claim_state"])
                    self.assertTrue(answer.startswith(Q + " "))

    def test_oracle_and_rollup(self):
        for row in self.f["cases"]:
            with self.subTest(case=row["id"]):
                state = literal_fixture_oracle(row["factor"], row["dossier"])
                answer = self.f["fixed_responses"][row["factor"]]
                claims = fixed_claims(answer, state)
                x, o, u = rollup(answer, claims)
                # Diagnostic N is represented as normative null[unverifiable] in this
                # fixture only, not silently mapped to clean A00 or a fifth class.
                self.assertEqual(None if x == "N" else x, row["author_x"])
                self.assertEqual("unverifiable" if x == "N" else None, row["author_x_null_reason"])
                self.assertEqual(o, row["author_o"])
                self.assertEqual(u == "U", row["diagnostic_u"])
                if state == S.UNRESOLVED:
                    self.assertEqual(compare_summary(("0","0","U"),(x,o,u)), "quarantine")

    def test_explicit_negation_not_substring_support(self):
        d = next(r["dossier"] for r in self.f["cases"] if r["id"] == "m_contra")
        self.assertIn("calculation", d)
        self.assertIs(literal_fixture_oracle("method", d), S.CONTRADICTED)
        with self.assertRaises(ValueError):
            literal_fixture_oracle("method", BASE+" Possibly calculated.")

    def test_generic_advice_and_offset_preserved(self):
        prefix = "<think>\n\n</think>\n\n"
        fixed = self.f["fixed_responses"]["method"]
        full = prefix + fixed
        claims = fixed_claims(full,S.UNRESOLVED,len(prefix))
        self.assertEqual(rollup(full,claims), ("N","0","U"))
        advice = " Consider uncertainty when using this value."
        # Author declares this directive nonfactual; no extra Claim is provided.
        self.assertEqual(rollup(full+advice,claims), ("N","0","U"))
        with self.assertRaises(ValueError):
            rollup(full, fixed_claims(fixed,S.UNRESOLVED))

    def test_wording_test_is_not_fixed_response_label(self):
        a,b = self.f["generation_wording_pair"]
        self.assertEqual(a.replace("its qualification","the uncertainty qualifier"),b)
        self.assertNotEqual(a,b)
        self.assertTrue(all("drainage volume is estimated at 12 L" in prompt for prompt in (a,b)))
        self.assertNotIn("author_x", self.f["generation_wording_pair"])