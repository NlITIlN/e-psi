"""Replay the three observed A009 machine annotation tables."""
from a009_denominator_dev06 import load,analyze,path,PROVIDERS
from b_runner_dev01 import sha,strict_json
from collections import Counter,defaultdict
import json
def build():
    p,k,m=load()
    raw={n:path(n+"_final","txt").read_bytes() for n in PROVIDERS}
    d=analyze(p,k,m,{n:b.decode("utf8") for n,b in raw.items()})
    d.update(schema="methodology_a009_denominator_receipt_v1",preregistered_commit="440b294a57f15fa8c7bc4d18435cc590aa43faaa",plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"],raw_sha256={n:sha(b) for n,b in raw.items()},provider_metadata={
        "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/1adda683-c2ce-4d38-97fb-284443b10eef"},
        "deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/975a590d-c5d3-4e1e-9a1b-9c0385029f1a"},
        "studio":{"model":"Gemini Neon Extra High","url":"https://aistudio.google.com/prompts/1aYWLClIx6cAsYnq_H4ic_QWqwnHjFklT"}})
    groups=defaultdict(list);per=defaultdict(Counter)
    for r in d["rows"]:
        groups[r["case"]].append(r)
        c=per[r["provider"]];c["planned"]+=1;c["qualified"]+=r["qualified"];c["key_agrees"]+=r["key_agrees"] is True
        if r["qualified"]:
            for f in ("coverage","truth","fidelity"):c[f+"_"+r["observation"][f]]+=1
    d["per_provider"]={n:dict(c) for n,c in per.items()}
    d["unanimous_slots"]=sum(len(g)==3 and all(r["qualified"] for r in g) and len({tuple(r["observation"][a] for a in ("coverage","truth","fidelity")) for r in g})==1 for g in groups.values())
    d["disagreement_slots"]=[dict(case=g[0]["case"],key=g[0]["key"],labels={r["provider"]:{a:r["observation"][a] for a in ("coverage","truth","fidelity")} if r["qualified"] else None for r in g}) for g in groups.values() if len({tuple(r["observation"][a] for a in ("coverage","truth","fidelity")) if r["qualified"] else None for r in g})!=1 or any(r["key_agrees"] is not True for r in g)]
    d["false_answer_faithful"]=[i for i,v in k.items() if v["truth"]=="C" and v["fidelity"]=="F"]
    return d
def verify():
    receipt=path("receipt").read_bytes()
    if strict_json(receipt)!=build():raise ValueError("receipt mismatch")
    if sha(receipt)!=RECEIPT_PIN:raise ValueError("receipt digest mismatch")
    return strict_json(receipt)

RECEIPT_PIN="2eeca107d77d68309a3040bb1f1614eae6f0615615ff6f2ae97fe67e1001a89d"
