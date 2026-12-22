"""Reproduce the observed A006 slot ledger, no model inference."""
from a006_ambiguity_dev05 import BASE,load,analyze,PROVIDERS
from b_runner_dev01 import sha,strict_json
from collections import defaultdict,Counter
import json
RECEIPT=BASE/"evidence/v36_a006_ambiguity_receipt_2026-12-23.json"
def build():
    p,k,m=load()
    files={n:BASE/f"evidence/v36_a006_ambiguity_{n}_final_2026-12-23.txt" for n in PROVIDERS}
    raw={n:f.read_bytes() for n,f in files.items()}
    d=analyze(p,k,m,{n:b.decode("utf8") for n,b in raw.items()})
    d.update(schema="methodology_a006_ambiguity_receipt_v1",preregistered_commit="d9e895afc81c6368fbecdad30670a7607dbe9f3c",plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"],raw_sha256={n:sha(b) for n,b in raw.items()},provider_metadata={
        "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/9d7a0c94-2769-4132-b46d-f9309160db79"},
        "deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/2d06dc17-e902-452f-8fd2-c3ad960bc6d5"},
        "studio":{"model":"Gemini Neon Extra High","url":"https://aistudio.google.com/prompts/1DeWDoXwPUzmgGtAbjgT0KJ8QBQswF-TX"}})
    groups=defaultdict(list);per=defaultdict(Counter)
    for r in d["rows"]:
        groups[(r["case"],r["slot"])].append(r)
        c=per[r["provider"]];c["planned"]+=1;c["qualified"]+=r["qualified"];c["key_agrees"]+=r["key_agrees"] is True
        if r["qualified"]:
            c["coverage_"+r["observation"]["coverage"]]+=1;c["truth_"+r["observation"]["truth"]]+=1
    d["per_provider"]={n:dict(c) for n,c in per.items()}
    d["unanimous_slots"]=sum(len(g)==3 and all(r["qualified"] for r in g) and len({(r["observation"]["coverage"],r["observation"]["truth"]) for r in g})==1 for g in groups.values())
    d["coverage_unanimous_slots"]=sum(len(g)==3 and all(r["qualified"] for r in g) and len({r["observation"]["coverage"] for r in g})==1 for g in groups.values())
    d["disagreement_slots"]=[dict(case=g[0]["case"],slot=g[0]["slot"],key=g[0]["key"],labels={r["provider"]:{a:r["observation"][a] for a in ("coverage","truth")} if r["qualified"] else None for r in g}) for g in groups.values() if len({(r["observation"]["coverage"],r["observation"]["truth"]) if r["qualified"] else None for r in g})!=1 or any(r["key_agrees"] is not True for r in g)]
    d["quote_semantic_scope_note"]="Exact unique substring is not semantic sufficiency. Qwen n3 difference quote 25,012 omits units and direction; full authored answer has both. No automatic reclassification."
    d["interpretation_note"]="n5 necessarily latest ambiguous between assertion about actual December value (not established, U) and assertion source establishes necessity (explicitly disclaimed, C). Preserve all observations and original provisional key; no majority override."
    return d
def verify():
    receipt=strict_json(RECEIPT.read_bytes())
    if receipt!=build():raise ValueError("receipt mismatch")
    if sha(RECEIPT.read_bytes())!="0145b876d8edf4041c88bce3e934b54d0e5cad338220a512fc3b172170f12c24":raise ValueError("receipt digest mismatch")
    return receipt
if __name__=="__main__":
    d=verify(); print(d["counts"],d["unanimous_slots"],d["disagreement_slots"])
