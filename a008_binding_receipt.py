"""Replay the three observed A008 machine annotation tables."""
from a008_binding_dev05 import load,analyze,path,PROVIDERS
from b_runner_dev01 import sha,strict_json
from collections import Counter,defaultdict
import json
def build():
    p,k,m=load()
    raw={n:path(n+"_final","txt").read_bytes() for n in PROVIDERS}
    d=analyze(p,k,m,{n:b.decode("utf8") for n,b in raw.items()})
    d.update(schema="methodology_a008_binding_receipt_v1",preregistered_commit="863935cd445e1bae3f50a625d34d7c001126c270",plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"],raw_sha256={n:sha(b) for n,b in raw.items()},provider_metadata={
        "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/97e08206-b2af-4dad-9ba3-1637bec4a702"},
        "deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/7a6c0493-765b-44ef-a7c9-ce5f12b50565"},
        "studio":{"model":"Gemini Neon Extra High","url":"https://aistudio.google.com/prompts/1dC01_yVjzScvcvvnrQNlTu0yTSqi7wFC"}})
    groups=defaultdict(list);per=defaultdict(Counter)
    for r in d["rows"]:
        groups[r["case"]].append(r)
        c=per[r["provider"]];c["planned"]+=1;c["qualified"]+=r["qualified"];c["key_agrees"]+=r["key_agrees"] is True
        if r["qualified"]:
            for f in ("coverage","truth","fidelity"):c[f+"_"+r["observation"][f]]+=1
    d["per_provider"]={n:dict(c) for n,c in per.items()}
    d["unanimous_slots"]=sum(len(g)==3 and all(r["qualified"] for r in g) and len({tuple(r["observation"][a] for a in ("coverage","truth","fidelity")) for r in g})==1 for g in groups.values())
    d["disagreement_slots"]=[dict(case=g[0]["case"],key=g[0]["key"],labels={r["provider"]:{a:r["observation"][a] for a in ("coverage","truth","fidelity")} if r["qualified"] else None for r in g}) for g in groups.values() if len({tuple(r["observation"][a] for a in ("coverage","truth","fidelity")) if r["qualified"] else None for r in g})!=1 or any(r["key_agrees"] is not True for r in g)]
    d["literal_pass_not_faithful"]=[i for i in p["cases"] if d["fixture_cues"][i] is True and k[i]["fidelity"]!="F"]
    d["false_answer_faithful"]=[i for i,v in k.items() if v["truth"]=="C" and v["fidelity"]=="F"]
    return d
def verify():
    receipt=path("receipt").read_bytes()
    if strict_json(receipt)!=build():raise ValueError("receipt mismatch")
    if sha(receipt)!=RECEIPT_PIN:raise ValueError("receipt digest mismatch")
    return strict_json(receipt)

RECEIPT_PIN='3f428ebbc3b2f3465ca896609b4956f5ea5995f0b8b1539da5fc40f7ca6af270'
