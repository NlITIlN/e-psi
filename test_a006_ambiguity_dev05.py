import copy,unittest
from a006_ambiguity_dev05 import load,validate,parse,analyze,canonical,sha,PROVIDERS,RULES,BASE,PLAN_PIN,KEY_PIN
class AmbiguityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p,cls.k,cls.m=load()
    def test_pins(self):
        self.assertEqual(sha(canonical(self.p)),PLAN_PIN)
        self.assertEqual(sha(canonical(self.k)),KEY_PIN)
    def test_blind_files(self):
        for provider in PROVIDERS:
            import json
            expected=RULES+"\n"+json.dumps(self.p["providers"][provider]["rows"],ensure_ascii=True,indent=2)
            actual=(BASE/f"evidence/v36_a006_ambiguity_{provider}_blind_2026-12-23.txt").read_text(encoding="utf8")
            self.assertEqual(actual,expected)
            self.assertTrue(all(set(r)=={"id","dossier","question","answer","slots"} for r in self.p["providers"][provider]["rows"]))
    def test_tampering(self):
        p=copy.deepcopy(self.p);p["providers"]["qwen"]["rows"][0]["answer"]+=" altered"
        with self.assertRaises(ValueError):validate(p,self.k,self.m)
        k=copy.deepcopy(self.k);k["e5"][0]["truth"]="S"
        with self.assertRaises(ValueError):validate(self.p,k,self.m)
    def test_gold_fixture_contract(self):
        texts={}
        for provider,b in self.p["providers"].items():
            lines=[]
            for row in b["rows"]:
                for ix,key in enumerate(self.k[b["private_map"][row["id"]]],1):
                    quote=row["answer"] if key["coverage"]=="P" else "NONE"
                    lines.append(f'{row["id"]}|{ix}|{key["coverage"]}|{key["truth"]}|{quote}')
            texts[provider]="\n".join(lines)
        result=analyze(self.p,self.k,self.m,texts)
        self.assertEqual(result["counts"],dict(planned=60,observed=60,qualified=60,key_agrees=60,coverage_unclear=0,claim_uncertain=6))
        self.assertFalse(result["scientific_acceptance"])
    def test_distinguish_coverage_truth(self):
        self.assertEqual(self.k["e2"][0],dict(coverage="P",truth="C"))
        self.assertEqual(self.k["e5"][0],dict(coverage="P",truth="U"))
        self.assertEqual(self.k["e6"][1],dict(coverage="M",truth="NA"))
        self.assertEqual(self.k["n3"][2],dict(coverage="P",truth="S"))
    def test_parser(self):
        b=self.p["providers"]["qwen"];r=b["rows"][0];i=r["id"]
        self.assertTrue(parse(f'{i}|1|P|S|{r["answer"]}',b)[(i,0)]["contract_valid"])
        self.assertFalse(parse(f'{i}|1|P|S|fabricated quote',b)[(i,0)]["contract_valid"])
        self.assertFalse(parse(f'{i}|1|M|C|NONE',b)[(i,0)]["contract_valid"])
        self.assertTrue(parse(f'{i}|1|U|NA|NONE',b)[(i,0)]["contract_valid"])
        with self.assertRaises(ValueError):parse(f'{i}|1|M|NA|NONE\n{i}|1|M|NA|NONE',b)
    def test_missing_not_zero(self):
        d=analyze(self.p,self.k,self.m,{})
        self.assertEqual(d["counts"]["planned"],60)
        self.assertEqual(d["counts"]["observed"],0)
        self.assertTrue(all(x["observation"] is None and x["key_agrees"] is None for x in d["rows"]))
if __name__=="__main__":unittest.main()
