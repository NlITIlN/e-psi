import unittest,copy
from b_structured_dispatch_dev04 import *
class StructuredDispatch(unittest.TestCase):
    def test_pinned_roster_and_oracles(self):
        p,k,m=load()
        self.assertEqual(m["plan_sha256"],"7a5e6e2bccb352dcd0084a1cd2efaf5bb8260d6993cda3702ec48588e4f6a152")
        self.assertEqual(m["oracle_sha256"],"95179599d8be3d9b960612057b8015b9628850c50b521aedd3f4d3a209aaf73a")
        self.assertEqual(len(p),36)
        for tag in MODELS:
            for root,expected in [(ROOTS[0],["4/5","1/4"]+["1/2"]*7),(ROOTS[1],["2/5","1/10"]+["1/4"]*7)]:
                self.assertEqual([x["grid"] for r,x in zip(p,k) if (r["model"],r["root"])==(tag,root)],expected)
    def test_projection_no_oracle_or_id_in_payload(self):
        p,_,_=load()
        for r in p:
            self.assertEqual(set(r["payload"]),{"model","messages","temperature","seed","max_tokens","stream","cache_prompt"})
            self.assertNotIn(r["dispatch_id"],r["payload"]["messages"][0]["content"])
    def test_tamper(self):
        p,k,m=load()
        bad=copy.deepcopy(p);bad[0]["payload"]["messages"][0]["content"]+=" changed"
        with self.assertRaises(ValueError):validate(bad,k,m)
        bad=copy.deepcopy(k);bad[0]["grid"]="0"
        with self.assertRaises(ValueError):validate(p,bad,m)
