"""Immutable second-wave A004 receipt: field agreement, not truth or new cases."""
import json,itertools
from collections import Counter,defaultdict
from a004_backfill_wave2 import BASE,PLAN,PROVIDERS,sha,canonical,analyze,load_frozen_plan, SOURCE
from t15_t16_reference import unique_pairs,no_nonfinite
OLD="evidence/v36_a004_machine_annotation_2026-12-22.json"
OUT="evidence/v36_a004_backfill_wave2_receipt_2026-12-23.json"
MODEL={
    "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/713da0a0-15e7-432f-9f7e-6d1831d5c5af","transport":"inline equivalent JSON; previous Qwen4-Max quota and Qwen3.8 attachment visibility fail; no previous labels or keys"},
    "deepseek":{"model":"DeepSeek DeepThink; Search off","url":"https://chat.deepseek.com/a/chat/s/5546b2f0-8626-4611-adc3-908b8e835a27","transport":"exact blind attachment"},
    "studio":{"model":"Gemini Neon Extra High; tools off","url":"https://aistudio.google.com/prompts/12ZV8KkR7laOmYzDDZAl3pALyLycst1dK","transport":"exact blind attachment"}
}
PROVIDER_OLD={"qwen":"qwen","deepseek":"deepseek","studio":"gemini_studio"}
def read(path):
    return json.loads((BASE/path).read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
def derive_o(fields):
    """Coverage-only O, no inference of X or unsupported claims."""
    if any(v=="M" for v in fields):return "1"
    if fields and all(v=="P" for v in fields):return "0"
    return None
def agreement(result):
    fields=defaultdict(dict); by_case=defaultdict(list);counts=Counter()
    for r in result["rows"]:
        key=(r["parent_case_id"],r["slot"])
        if r["provider"] in fields[key]:raise ValueError("duplicate key")
        state=r["observation"]["state"] if r["qualified"] else None
        fields[key][r["provider"]]=state;by_case[(r["provider"],r["parent_case_id"])].append(state)
        counts["qualified"]+=state is not None
        if state is not None:counts[state]+=1
    pairs={}
    for a,b in itertools.combinations(PROVIDERS,2):
        pairs[f"{a}:{b}"]={"planned":len(fields),"comparable":0,"agree":0}
        for v in fields.values():
            if v.get(a) is not None and v.get(b) is not None:
                pairs[f"{a}:{b}"]["comparable"]+=1
                pairs[f"{a}:{b}"]["agree"]+=v[a]==v[b]
    unanimous=0;fully_observed=0;conflicts=[]
    for (case,slot),v in fields.items():
        complete=all(v.get(p) is not None for p in PROVIDERS)
        fully_observed+=complete
        unanimous+=complete and len(set(v.values()))==1
        if complete and len(set(v.values()))>1:conflicts.append({"case":case,"slot":slot,"states":v})
    f=read(SOURCE); old=read(OLD); old_o={}
    for provider,old_provider in PROVIDER_OLD.items():
        mapping={x["blind_id"]:x["case_id"] for x in f["dispatch_manifest"][old_provider]}
        for v in old["providers"][old_provider]["verdicts"]:
            old_o[(provider,mapping[v["blind_id"]])]=v["o"]
    comparisons=[]
    for (provider,case),states in sorted(by_case.items()):
        derived=derive_o(states);previous=old_o[(provider,case)]
        comparisons.append({"provider":provider,"case":case,"previous_composite_o":previous,
          "backfill_derived_o":derived,"match":None if derived is None else derived==previous})
    return {"planned_unique_fields":len(fields),"fully_observed":fully_observed,"unanimous":unanimous,
        "pairwise":pairs,"state_counts":dict(counts),"field_disagreements":conflicts,
        "derived_o_comparisons":comparisons,
        "o_comparable":sum(x["match"] is not None for x in comparisons),
        "o_matching":sum(x["match"] is True for x in comparisons),
        "o_conflicts":[x for x in comparisons if x["match"] is False]}
def build():
    plan=load_frozen_plan();raws={};hashes={}
    for provider in PROVIDERS:
        file=f"evidence/v36_a004_backfill_{provider}_raw_2026-12-23.txt"
        raw=(BASE/file).read_bytes().decode("utf8")
        raws[provider]=raw;hashes[provider]=sha(raw.replace("\r\n","\n").encode())
    result=analyze(plan,raws)
    return {"schema":"A004_wave2_receipt_v1","scope":"methodology-only; no model training",
      "plan_commit":"474751f02f9650829c7d85a253d40db57bc44886",
      "plan_canonical_sha256":sha(canonical(plan)),"old_receipt_canonical_sha256":sha(canonical(read(OLD))),
      "raw_final_lf_sha256":hashes,"providers":MODEL,
      "dispatch_deviation":"DeepSeek and Studio wrappers said 20 rows; ten ID rows with two slot fields each were required by frozen packet, and both followed it. Qwen4-Max quota, Qwen3.8-Max previous attachment unseen, then equivalent inline data. No old verdicts disclosed. Same providers previously saw related cases; independence is not established.",
      "quote_note":"Unique exact substring validation is not sufficient proof of semantic scope; whole answer is retained. Qwen numeric-only EIA snippets may require surrounding answer to establish scope.",
      "original_planned_fields":330,"original_observed_fields":198,"original_not_observed_fields":132,
      "historical_wave1_unchanged":True,"remaining_unobserved_after_distinct_backfill":132-result["counts"]["qualified"],
      "result":result,"agreement":agreement(result),"scientific_acceptance":False,"holdout_touched":False}
if __name__=="__main__":
    d=build()
    with (BASE/OUT).open("x",encoding="utf8") as f:json.dump(d,f,ensure_ascii=True,indent=2,allow_nan=False);f.write("\n")
    print(d["result"]["counts"]); print({k:v for k,v in d["agreement"].items() if k not in ("derived_o_comparisons","field_disagreements")})
