import unittest
from copy import deepcopy
from fractions import Fraction as F
from episode_card_dev27 import digest,validate_card,validate_quote,validate_component,noisy_or,union_bounds,checks

class EpisodeCardDev27(unittest.TestCase):
    def fixture(self):
        src={"a":"\u041b\u0443\u043d\u0430 \U0001f313: 12 L. Again 12 L."}
        q="12 L";s=src["a"];a=s.index(q)
        c=dict(schema_version="3.5-prospective-reference",scope="method-development/evaluation",
          quotes=[dict(source_id="a",sha256=digest(s),start=a,end=a+len(q),quote=q)],
          basis="Displayed value",alternative="Scope may differ",next_check="Check the original source",replay="fixture-v1",
          components={"a":dict(state="observed",value="12",interval=["11","13"],reason="display"),
          "b":dict(state="unknown",value=None,interval=["0","1"],reason="no observation"),
          "c":dict(state="undefined",value=None,interval=None,reason="zero denominator")},route="research_only")
        return src,c
    def test_exact_unicode_source_and_repeated_quote(self):
        s,c=self.fixture();self.assertTrue(validate_card(c,s,["a","b","c"]))
        span=deepcopy(c["quotes"][0]);span["start"]=s["a"].rindex("12 L");span["end"]=span["start"]+4
        self.assertTrue(validate_quote(span,s))
        for bad in (dict(start=True),dict(start=span["start"]+1),dict(sha256="0"*64),dict(quote="12 l")):
            z=dict(span,**bad)
            with self.assertRaises(ValueError):validate_quote(z,s)
    def test_missing_undefined_and_no_release(self):
        s,c=self.fixture()
        for change in ({"route":"release"},{"quotes":[]},{"components":{"a":c["components"]["a"]}}):
            with self.assertRaises(ValueError):validate_card(dict(c,**change),s,["a","b","c"])
        for row in (dict(state="unknown",value="0",interval=None,reason="missing"),
                    dict(state="undefined",value=None,interval=["0","1"],reason="undefined"),
                    dict(state="observed",value="1",interval=["2","3"],reason="outside"),
                    dict(state="observed",value="2/4",interval=None,reason="noncanonical")):
            with self.assertRaises(ValueError):validate_component(row)
    def test_noisy_or_dependence(self):
        p=F(3,5);self.assertEqual(noisy_or((p,p)),F(21,25));self.assertEqual(union_bounds((p,p)),(p,F(1)))
        d=checks();self.assertEqual(d["joint_rosters"],4352);self.assertEqual(d["marginal_vectors"],150)
        self.assertFalse(d["logistic_candidate_fitted"]);self.assertFalse(d["scientific_acceptance"])
