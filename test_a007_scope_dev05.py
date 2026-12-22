import unittest,copy,json
from a007_scope_dev05 import *
class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p,cls.k,cls.m=load()
    def test_blind_bytes(self):
        for provider in PROVIDERS:
            rows=self.p["providers"][provider]["rows"]
            self.assertEqual(path(provider+"_blind","txt").read_text(encoding="utf8"),RULES+"\n"+json.dumps(rows,ensure_ascii=True,indent=2))
            self.assertTrue(all(set(r)=={"id","dossier","question","answer","slots"} for r in rows))
    def test_world_vs_source(self):
        for i in ("n","t"):
            self.assertEqual([self.k[i+str(x)][0]["truth"] for x in (1,2,3,4)],["U","C","S","S"])
        self.assertEqual(self.k["n5"][0]["truth"],"U")
        self.assertEqual(self.k["t5"][0]["truth"],"C")
    def test_quote_scope_not_truth(self):
        b=self.p["providers"]["qwen"]
        ident=next(i for i,c in b["private_map"].items() if c=="n6")
        obs=parse(f"{ident}|3|P|S|25,012",b)[(ident,2)]
        self.assertTrue(obs["contract_valid"])
        self.assertFalse(quote_scope(obs,self.k["n6"][2]))
        full=parse(f"{ident}|3|P|S|The January 2026 value is 25,012 thousand bushels higher than January 2025.",b)[(ident,2)]
        self.assertTrue(quote_scope(full,self.k["n6"][2]))
    def test_tamper(self):
        p=copy.deepcopy(self.p);p["providers"]["qwen"]["rows"][0]["answer"]+="x"
        with self.assertRaises(ValueError):validate(p,self.k,self.m)
    def test_missing(self):
        d=analyze(self.p,self.k,self.m,{})
        self.assertEqual(d["counts"]["planned"],48)
        self.assertEqual(d["counts"]["observed"],0)
        self.assertTrue(all(r["key_agrees"] is None and r["quote_literal_cues_present"] is None for r in d["rows"]))
    def test_full_fixture(self):
        txt={}
        for provider,b in self.p["providers"].items():
            lines=[]
            for row in b["rows"]:
                for ix,key in enumerate(self.k[b["private_map"][row["id"]]],1):
                    quote=row["answer"] if key["coverage"]=="P" else "NONE"
                    lines.append(f'{row["id"]}|{ix}|{key["coverage"]}|{key["truth"]}|{quote}')
            txt[provider]="\n".join(lines)
        d=analyze(self.p,self.k,self.m,txt)
        self.assertEqual(d["counts"],dict(planned=48,observed=48,qualified=48,key_agrees=48,cue_evaluable=45,cue_all_present=45))
        self.assertFalse(d["scientific_acceptance"])
if __name__=="__main__":unittest.main()
