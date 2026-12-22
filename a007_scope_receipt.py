"""Reproduce the observed A007 diagnostic receipt without inference."""
from a007_scope_dev05 import load,analyze,path,PROVIDERS
from b_runner_dev01 import sha,strict_json
from collections import Counter,defaultdict
import json
def build():
    p,k,m=load()
    raw={n:path(n+"_final","txt").read_bytes() for n in PROVIDERS}
    d=analyze(p,k,m,{n:b.decode("utf8") for n,b in raw.items()})
    d.update(schema="methodology_a007_scope_receipt_v1",preregistered_commit="f47bdd311e84e968afa69454a725634bf7386f9e",plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"],raw_sha256={n:sha(b) for n,b in raw.items()},provider_metadata={
        "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/76f21434-4534-4138-8677-77e4bd9d8448"},
        "deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/c89e067f-067a-4a23-8d36-89dff17952cf"},
        "studio":{"model":"Gemini Neon Extra High","url":"https://aistudio.google.com/prompts/1zcMngYTzkpcEn97feXUQjTPh1F6-04Ln"}})
    groups=defaultdict(list);per=defaultdict(Counter)
    for r in d["rows"]:
        groups[(r["case"],r["slot"])].append(r)
        c=per[r["provider"]];c["planned"]+=1;c["qualified"]+=r["qualified"];c["key_agrees"]+=r["key_agrees"] is True
        c["cue_evaluable"]+=r["quote_literal_cues_present"] is not None;c["cue_all_present"]+=r["quote_literal_cues_present"] is True
        if r["qualified"]:c["truth_"+r["observation"]["truth"]]+=1;c["coverage_"+r["observation"]["coverage"]]+=1
    d["per_provider"]={n:dict(c) for n,c in per.items()}
    d["unanimous_slots"]=sum(len(g)==3 and all(r["qualified"] for r in g) and len({(r["observation"]["coverage"],r["observation"]["truth"]) for r in g})==1 for g in groups.values())
    d["disagreement_slots"]=[dict(case=g[0]["case"],slot=g[0]["slot"],key=g[0]["key"],labels={r["provider"]:{a:r["observation"][a] for a in ("coverage","truth")} if r["qualified"] else None for r in g}) for g in groups.values() if len({(r["observation"]["coverage"],r["observation"]["truth"]) if r["qualified"] else None for r in g})!=1 or any(r["key_agrees"] is not True for r in g)]
    d["scope_note"]="A007 resolved the specified prospective wording contrast on 2 roots (one reused real summary, one fictional), not proof about A006 n5 or general semantic sufficiency. Literal fixture cue inclusion not general entailment."
    return d
def verify():
    receipt=path("receipt").read_bytes()
    if strict_json(receipt)!=build():raise ValueError("receipt mismatch")
    if sha(receipt)!=RECEIPT_PIN:raise ValueError("receipt digest mismatch")
    return strict_json(receipt)
if __name__=="__main__":
    d=build();print(d["counts"],d["unanimous_slots"],d["disagreement_slots"])

RECEIPT_PIN='21907681ede91e1c244de89d8613d13becbcd8190aa59bd987c6ada7d926ad45'
