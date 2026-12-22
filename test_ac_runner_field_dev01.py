import unittest,copy
from ac_runner_field_dev01 import *
class FieldLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.a=plan();cls.o=evidence()
    def test_denominators(self):
        d=audit(self.p,self.a,self.o)["counts"]
        self.assertEqual(d["a004"]["eligible"],330);self.assertEqual(d["a004"]["null:not_observed"],132)
        self.assertEqual(d["a005"]["eligible"],384);self.assertEqual(d["a005"]["null:unverifiable_quote"],1)
        self.assertEqual(d["c_live"]["eligible"],576);self.assertEqual(d["c_live"]["null:unverifiable_quote"],3)
        self.assertEqual(d["c_rubric"]["eligible"],108);self.assertEqual(d["c_rubric"]["contract_valid"],108)
    def test_exact_unicode_and_ambiguity(self):
        self.assertEqual(spans("A 🚀 A","🚀"),{"status":"exact_unique","spans":[[2,3]]})
        self.assertEqual(spans("aaaa","aa"),{"status":"ambiguous_exact","spans":[[0,2],[1,3],[2,4]]})
        self.assertEqual(spans("A B","a b")["status"],"nonexact")
    def test_missing_stays_unknown(self):
        o=self.o.copy();k=next(k for k in o if k[0]=="a005");o.pop(k);d=audit(self.p,self.a,o)
        self.assertEqual(d["counts"]["a005"]["eligible"],384);self.assertEqual(d["counts"]["a005"]["null:not_observed"],1)
    def test_wrong_format_and_extra(self):
        o=copy.deepcopy(self.o);k=next(k for k in o if k[0]=="a005");o[k]["value"]="nonsense"
        self.assertEqual(audit(self.p,self.a,o)["counts"]["a005"]["null:invalid_enum"],1)
        o["unplanned","x","y","z"]=o[k]
        with self.assertRaises(ValueError):audit(self.p,self.a,o)
    def test_no_majority_override(self):
        d=audit(self.p,self.a,self.o);self.assertTrue(any(x["batch"]=="c_rubric" and x["field"]=="fidelity" for x in d["nonunanimous_or_unqualified"]))
        self.assertFalse(d["scientific_acceptance"])
    def test_fixed_plan_artifact(self):
        p=BASE/"evidence/v36_ac_runner_field_plan_dev01.jsonl"; raw=p.read_bytes()
        d=read("evidence/v36_ac_runner_field_ledger_dev01_2026-12-23.json")
        self.assertEqual(digest(raw),d["physical_plan_sha256"]);self.assertEqual([json.loads(l) for l in raw.splitlines()],self.p)
        self.assertEqual(d["result"],audit(self.p,self.a,self.o))

