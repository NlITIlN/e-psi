import json,unittest
from a011_annotation_reference import load_frozen,analyze,anchors,witness
from a011_local_receipt import PROVIDERS
class A011AnnotationTests(unittest.TestCase):
    def setUp(self):self.d,self.b=load_frozen()
    def test_all_missing_preserves_denominators(self):
        r=analyze(self.d,self.b,{})
        self.assertEqual((r["planned"],r["unique_slots"],r["fully_qualified_slots"],r["unique_narrow_anchors"]),(96,32,0,13))
        self.assertEqual(len(r["rows"]),96)
        self.assertTrue(all(x["narrow_anchor_match"] is None for x in r["rows"]))
    def test_synthetic_all_missing_claims_not_votes_absence(self):
        raw={}
        for p in PROVIDERS:
            raw[p]="\n".join(json.dumps(dict(id=x["id"],slot=i,coverage="M",truth="NA",fidelity="NA",quote=None))
                for x in self.b["providers"][p]["rows"] for i in range(1,len(x["slots"])+1))
        r=analyze(self.d,self.b,raw)
        self.assertEqual(r["fully_qualified_slots"],32)
        self.assertEqual(r["unanimous_all_labels"],32)
        self.assertEqual(sum(r["per_provider"][p]["narrow_anchor_match"] for p in PROVIDERS),0)
        self.assertFalse(r["scientific_acceptance"])
    def test_duplicate_and_quote_context_diagnostic(self):
        p="qwen";packet=self.b["providers"][p];dmap={r["dispatch_id"]:r for r in self.d["rows"]}
        row=next(x for x in packet["rows"] if (dmap[packet["private_map"][x["id"]]]["model"],dmap[packet["private_map"][x["id"]]]["label"])==("1.7b","reserve_marker"))
        raw=json.dumps(dict(id=row["id"],slot=1,coverage="P",truth="C",fidelity="F",quote="57,000,000"))
        out=analyze(self.d,self.b,{p:raw});a=next(x for x in out["rows"] if x["provider"]==p and x["model"]=="1.7b" and x["label"]=="reserve_marker" and x["slot"]==1)
        self.assertTrue(a["qualified"]);self.assertTrue(a["narrow_anchor_match"]);self.assertTrue(a["F_with_missing_witness"])
        self.assertFalse(out["quote_witness_is_semantic_validation"])
        dup=analyze(self.d,self.b,{p:raw+"\n"+raw})
        self.assertEqual(dup["per_provider"][p]["qualified"],0)
        self.assertEqual(len(dup["parse_errors"][p]),1)
    def test_anchors_and_precision(self):
        self.assertEqual(len(anchors()),13)
        self.assertNotIn(("8b","share",1),anchors())
        self.assertEqual(witness("the corrected reserve figure is 57,000,000",anchors()[("1.7b","reserve_marker",1)]),{"value_witness":True,"local_context_witness":True})
if __name__=="__main__":unittest.main()