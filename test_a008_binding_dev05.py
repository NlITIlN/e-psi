import unittest,copy
from a008_binding_dev05 import *
class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p,cls.k,cls.m=load()
    def test_exact_quote_and_cues_counterexample(self):
        for case in ("f3","f7","g5"):
            self.assertTrue(cue_pass(self.p["cases"][case],self.k[case]))
            self.assertIn(self.k[case]["fidelity"],("I","D"))
        self.assertEqual(self.k["f2"]["truth"],"C")
        self.assertEqual(self.k["f2"]["fidelity"],"F")
        self.assertEqual(token_bag(self.p["cases"]["f1"]["answer"]),token_bag(self.p["cases"]["f2"]["answer"]))
    def test_paraphrase_and_scope(self):
        self.assertEqual(self.k["g3"]["fidelity"],"I")
        self.assertEqual(self.k["g3"]["coverage"],"P")
        self.assertEqual(self.k["g4"]["fidelity"],"F")
        self.assertEqual(self.k["g6"]["coverage"],"M")
        self.assertEqual(self.k["g7"]["truth"],"U")
        self.assertEqual(self.k["g7"]["fidelity"],"F")
    def test_files(self):
        for pr in PROVIDERS:
            rows=self.p["providers"][pr]["rows"]
            self.assertEqual(path(pr+"_blind","txt").read_text(encoding="utf8"),RULES+"\n"+json.dumps(rows,ensure_ascii=True,indent=2))
            self.assertTrue(all(set(r)=={"id","dossier","question","answer","slot","proposed_excerpt"} for r in rows))
    def test_fixture(self):
        txt={}
        for pr,b in self.p["providers"].items():
            txt[pr]="\n".join(f"{i}|{self.k[c]['coverage']}|{self.k[c]['truth']}|{self.k[c]['fidelity']}" for i,c in b["private_map"].items())
        d=analyze(self.p,self.k,self.m,txt)
        self.assertEqual(d["counts"],dict(planned=42,observed=42,qualified=42,joint_key_agrees=42,coverage_truth_key_agrees=42,fidelity_key_agrees=42))
        self.assertFalse(d["scientific_acceptance"])
    def test_duplicates_absences(self):
        b=self.p["providers"]["qwen"];i=next(iter(b["private_map"]))
        d=analyze(self.p,self.k,self.m,{"qwen":f"{i}|P|S|F\n{i}|P|S|F\nNOT_AN_ID|P|S|F"})
        self.assertEqual(d["counts"]["observed"],1)
        self.assertEqual(d["counts"]["qualified"],0)
        self.assertEqual(len(d["parse_errors"]["qwen"]),2)
        self.assertTrue(all(r["key_agrees"] is None for r in d["rows"]))
    def test_tamper(self):
        p=copy.deepcopy(self.p);p["providers"]["qwen"]["rows"][0]["proposed_excerpt"]="altered"
        with self.assertRaises(ValueError):validate(p,self.k,self.m)
if __name__=="__main__":unittest.main()
