import unittest,copy
from a004_backfill_wave2 import *
class BackfillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=json.loads((BASE/PLAN).read_bytes())
    def test_plan_and_blind(self):
        self.assertTrue(validate(self.p));self.assertEqual(len(self.p["original_parent_cases"]),10)
        for provider in PROVIDERS:
            t=prompt(self.p,provider)
            self.assertNotIn("a004_01",t);self.assertNotIn("author_key",t);self.assertNotIn("private_map",t)
            self.assertEqual(t,(BASE/f"evidence/v36_a004_backfill_{provider}_blind_2026-12-23.txt").read_text(encoding="utf8"))
    def test_missing_stays_missing(self):
        d=analyze(self.p,{});self.assertEqual(d["counts"],{"planned":60,"observed":0,"qualified":0});self.assertTrue(all(r["observation"] is None for r in d["rows"]))
    def test_parse_exact_and_bad_quote(self):
        p=self.p["providers"]["qwen"];r=p["rows"][0];a=r["answer"]
        good=parse(r["id"]+"|P|"+a+"|M|NONE",p)[r["id"]]
        self.assertTrue(good[0]["contract_valid"]);self.assertTrue(good[1]["contract_valid"])
        bad=parse(r["id"]+"|P| "+a+"|M|NONE",p)[r["id"]]
        self.assertFalse(bad[0]["contract_valid"])
    def test_duplicate_invalid(self):
        p=self.p["providers"]["qwen"];i=p["rows"][0]["id"];line=i+"|M|NONE|M|NONE"
        with self.assertRaises(ValueError):parse(line+"\n"+line,p)
    def test_tamper(self):
        d=copy.deepcopy(self.p);d["providers"]["qwen"]["rows"][0]["answer"]="changed"
        with self.assertRaises(ValueError):validate(d)
    def test_one_provider_no_new_case(self):
        t="\n".join(r["id"]+"|M|NONE|U|NONE" for r in self.p["providers"]["qwen"]["rows"]);v=analyze(self.p,{"qwen":t})
        self.assertEqual(v["counts"],{"planned":60,"observed":20,"qualified":10});self.assertTrue(all(not r["is_new_independent_case"] for r in v["rows"]))

