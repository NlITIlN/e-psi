import unittest,copy
from a009_denominator_dev06 import *
class A009DenominatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p,cls.k,cls.m=load()
    def test_population_denominator(self):
        self.assertEqual(self.k["b1"],dict(coverage="P",truth="S",fidelity="F"))
        self.assertEqual(self.k["b2"],dict(coverage="P",truth="C",fidelity="F"))
        self.assertEqual(self.k["b3"],dict(coverage="M",truth="NA",fidelity="NA"))
        self.assertEqual(self.k["b4"]["fidelity"],"D")
        self.assertEqual(self.k["b5"]["fidelity"],"I")
    def test_arithmetic_world_source(self):
        self.assertEqual([self.k[i]["truth"] for i in ("b6","b7","b8")],["S","U","C"])
        self.assertEqual([self.k[i]["truth"] for i in ("n2","n3","n4","n5","n7")],["C","U","C","S","C"])
        self.assertEqual(self.k["n8"]["coverage"],"M")
    def test_lineage_and_tamper(self):
        self.assertEqual(self.p["linked_provenance"],{"bls_atus_2025_cps_linked":"bls_april_2020_employment_snapshot"})
        self.assertFalse(self.p["independence_claimed"])
        p=copy.deepcopy(self.p);p["providers"]["qwen"]["rows"][0]["answer"]+=" altered"
        with self.assertRaises(ValueError):validate(p,self.k,self.m)
    def test_blind_bytes(self):
        for pr in PROVIDERS:
            rows=self.p["providers"][pr]["rows"]
            self.assertEqual(path(pr+"_blind","txt").read_text(encoding="utf8"),RULES+"\n"+json.dumps(rows,ensure_ascii=True,indent=2))
            self.assertTrue(all(set(r)=={"id","dossier","question","answer","slot","proposed_excerpt"} for r in rows))
    def test_fixed_oracle(self):
        txt={}
        for pr,b in self.p["providers"].items():
            txt[pr]="\n".join(f"{i}|{self.k[c]['coverage']}|{self.k[c]['truth']}|{self.k[c]['fidelity']}" for i,c in b["private_map"].items())
        d=analyze(self.p,self.k,self.m,txt)
        self.assertEqual(d["counts"],dict(planned=48,observed=48,qualified=48,joint_key_agrees=48,coverage_truth_key_agrees=48,fidelity_key_agrees=48))
        self.assertFalse(d["scientific_acceptance"])
    def test_missing_and_duplicate(self):
        b=self.p["providers"]["qwen"];i=next(iter(b["private_map"]))
        d=analyze(self.p,self.k,self.m,{"qwen":f"{i}|P|S|F\n{i}|P|S|F"})
        self.assertEqual(d["counts"]["observed"],1)
        self.assertEqual(d["counts"]["qualified"],0)
        self.assertTrue(all(r["key_agrees"] is None for r in d["rows"]))
if __name__=="__main__":unittest.main()
