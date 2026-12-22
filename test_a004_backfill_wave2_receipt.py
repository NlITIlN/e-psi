import copy,unittest
from a004_backfill_wave2 import *
from a004_backfill_wave2_receipt import build,read,OUT,derive_o,agreement
class BackfillReceiptTests(unittest.TestCase):
    def test_exact_frozen_plan(self):
        plan=load_frozen_plan()
        self.assertEqual(sha(canonical(plan)),PLAN_CANONICAL_SHA)
    def test_schema_rules_and_denominators(self):
        for key,value in (("schema","changed"),("rules","changed"),("planned_cases",11),("planned_slots_per_provider",19)):
            with self.subTest(key=key):
                d=copy.deepcopy(load_frozen_plan());d[key]=value
                with self.assertRaises(ValueError):validate(d)
    def test_opaque_id(self):
        d=copy.deepcopy(load_frozen_plan());packet=d["providers"]["qwen"]
        old=packet["rows"][0]["id"];packet["rows"][0]["id"]="train01"
        packet["private_map"]["train01"]=packet["private_map"].pop(old)
        with self.assertRaises(ValueError):validate(d)
    def test_raw_receipt_replay(self):
        d=build();self.assertEqual(d,read(OUT))
        self.assertEqual(d["result"]["counts"],{"planned":60,"observed":60,"qualified":60})
        self.assertEqual(d["agreement"]["state_counts"],{"qualified":60,"P":45,"M":15})
        self.assertEqual(d["agreement"]["unanimous"],20)
        self.assertEqual(d["agreement"]["o_matching"],30)
        self.assertEqual(d["agreement"]["o_conflicts"],[])
        self.assertEqual(d["remaining_unobserved_after_distinct_backfill"],72)
        self.assertFalse(d["scientific_acceptance"])
        self.assertTrue(d["historical_wave1_unchanged"])
    def test_coverage_only_O(self):
        for fields,expected in ((["P","P"],"0"),(["P","M"],"1"),([None,"M"],"1"),(["P",None],None),(["P","U"],None),([],None)):
            with self.subTest(fields=fields):self.assertEqual(derive_o(fields),expected)
    def test_missing_and_conflict_denominators(self):
        p=load_frozen_plan();r=analyze(p,{})
        a=agreement(r);self.assertEqual(a["planned_unique_fields"],20)
        self.assertEqual(a["unanimous"],0);self.assertEqual(a["o_comparable"],0)
        self.assertTrue(all(v["comparable"]==0 for v in a["pairwise"].values()))
