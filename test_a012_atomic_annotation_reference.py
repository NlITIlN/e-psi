import unittest,json
from a012_atomic_annotation_reference import analyze,frozen,packet_for,SPANS,PROVIDERS

def synthetic_oracle_response(provider):
    _,g,b=frozen();p=packet_for(provider,b);rows=[]
    for item in p["rows"]:
        orig=p["private_map"][item["id"]]
        for slot in (1,2):
            k=(orig,slot);c,t=g[k];q=SPANS.get(k)
            rows.append(dict(id=item["id"],slot=slot,coverage=c,truth=t,quote=q,fidelity="F" if q else "NA"))
    return [json.dumps(r,separators=(",",":")) for r in rows]

class A012AnnotationAnalyzerTests(unittest.TestCase):
    def test_controlled_fixture_only(self):
        d=analyze({p:"\n".join(synthetic_oracle_response(p)) for p in PROVIDERS})
        self.assertEqual((d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"]),(32,32,32))
        for p in PROVIDERS:
            c=d["per_provider"][p]
            self.assertEqual((c["planned"],c["qualified"],c["key_matches"],c["exact_unique"],c["contains_authored_witness"]),(32,32,32,19,19))
            self.assertEqual(c["F_without_authored_witness"],0)
        self.assertFalse(d["human_gold"])
    def test_empty_and_duplicate_never_impute(self):
        q=synthetic_oracle_response("qwen");s=synthetic_oracle_response("studio")
        q.append(q[0])
        d=analyze({"qwen":"\n".join(q),"studio":"\n".join(s)})
        self.assertEqual((d["per_provider"]["qwen"]["qualified"],d["per_provider"]["deepseek"]["qualified"]),(31,0))
        self.assertEqual(d["fully_qualified_slots"],0)
        self.assertEqual(d["parse_errors"]["qwen"][0]["reason"],"duplicate_slot")
    def test_exact_quote_not_sufficient(self):
        q=synthetic_oracle_response("qwen");_,_,b=frozen()
        id=next(k for k,v in b["packets"]["qwen"]["private_map"].items() if v=="e2")
        for i,line in enumerate(q):
            x=json.loads(line)
            if x["id"]==id and x["slot"]==2:
                x["quote"]="The record establishes this exact production."
                q[i]=json.dumps(x,separators=(",",":"))
        d=analyze({"qwen":"\n".join(q)})
        x=next(r for r in d["rows"] if r["provider"]=="qwen" and r["case"]=="e2" and r["slot"]==2)
        self.assertTrue(x["qualified"]);self.assertTrue(x["key_match"])
        self.assertTrue(x["F_without_authored_witness"])
        self.assertEqual(d["per_provider"]["qwen"]["key_matches"],32)
    def test_missing_false_denial_still_disagrees(self):
        q=synthetic_oracle_response("qwen");_,_,b=frozen()
        id=next(k for k,v in b["packets"]["qwen"]["private_map"].items() if v=="d2")
        for i,line in enumerate(q):
            x=json.loads(line)
            if x["id"]==id and x["slot"]==2:
                x.update(coverage="M",truth="NA",quote=None,fidelity="NA")
                q[i]=json.dumps(x,separators=(",",":"))
        d=analyze({"qwen":"\n".join(q)})
        x=next(r for r in d["rows"] if r["provider"]=="qwen" and r["case"]=="d2" and r["slot"]==2)
        self.assertTrue(x["qualified"]);self.assertFalse(x["key_match"])
        self.assertEqual(d["critical_contrasts"]["false_denial_vs_silence"]["qwen"],{"planned":4,"qualified":4,"matches":3})
