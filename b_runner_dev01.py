"""Versioned B technical runner contract. Replay only; no new model calls or scientific release."""
import hashlib,json,re,base64,random
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from bc_candidate_reference import B_SCENARIOS,B_ARMS,render_b,b_oracle,rounded
from b_asymmetric_reference import SCENARIO
from b_transfer_reference import ROOTS,FAMILIES,render,oracle as transfer_oracle,STEP
from b_grammar_diagnostics import contrast,logit
from t15_t16_reference import unique_pairs,no_nonfinite

BASE=Path(__file__).parent
CONTROL=("C1","C2","C3")
MODELS={"1.7b":"qwen3-1.7b-q4km","8b":"qwen3-8b-q4km"}
DISK={"disk_base":B_SCENARIOS[0],"disk_prior_40":(*B_SCENARIOS[0][:2],"0.40",*B_SCENARIOS[0][3:]),"disk_prior_80":(*B_SCENARIOS[0][:2],"0.80",*B_SCENARIOS[0][3:]),"disk_asymmetric":SCENARIO}
BLOCKS=tuple(DISK)+ROOTS
RECEIPTS={"disk_base":"v36_b_grammar_2026-12-22.json","disk_prior":"v36_b_prior_2026-12-22.json","disk_asymmetric":"v36_b_asymmetric_2026-12-22.json","transfer":"v36_b_transfer_2026-12-22.json"}
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def strict_json(b):return json.loads(b,object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
def prompt(block,arm):return render_b(DISK[block],arm) if block in DISK else render(block,arm)
def prior(block):return F(DISK[block][2]) if block in DISK else FAMILIES[block]["prior"]
def plan(seed,plan_id):
    """Preregistered factor roster only: no oracle or observed outputs read."""
    if type(seed) is not int or not re.fullmatch(r"[a-z0-9_-]{1,64}",plan_id):raise ValueError("invalid plan identity")
    rng=random.Random(seed)
    rows=[]
    for model,alias in MODELS.items():
        for block in BLOCKS:
            for arm in B_ARMS:
                ident=sha(f"{plan_id}:{rng.getrandbits(256):064x}".encode())[:32]
                rows.append(dict(case_id=ident,model=model,block=block,root="fictional_blue_disk" if block in DISK else block,arm=arm,payload=dict(model=alias,messages=[dict(role="user",content=prompt(block,arm))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)))
    rng.shuffle(rows)
    if len({r["case_id"] for r in rows})!=126:raise ValueError("collision")
    return rows
def projection(rows):
    return [{"case_id":r["case_id"],"payload":r["payload"]} for r in rows]
def oracle_rows(rows):
    """Read the frozen prompt, cross-check exact posterior with separate joint calculation."""
    out=[]
    for row in rows:
        block,arm=row["block"],row["arm"]
        p=row["payload"]["messages"][0]["content"]
        if p!=prompt(block,arm):raise ValueError("plan prompt mismatch")
        if block in DISK:
            x,g,lr=b_oracle(p)
            a,b=map(F,DISK[block][3:5]);v=prior(block)
            if arm=="T-":a,b=1-a,1-b
            elif arm!="T+":a=b=F(1)
            joint=v*a/(v*a+(1-v)*b)
            if x!=joint or g!=rounded(joint,STEP):raise ValueError("joint oracle mismatch")
        else:
            rr,aa,x,g,lr=transfer_oracle(p)
            if (rr,aa)!=(block,arm):raise ValueError("oracle mapping mismatch")
        out.append(dict(case_id=row["case_id"],exact=str(x),grid=str(g),lr=str(lr)))
    return out
def manifest(rows,keys):
    return dict(schema="v36_b_technical_runner_v1",plan_sha256=sha(canonical(rows)),oracle_sha256=sha(canonical(keys)),planned=126,scientific_acceptance=False,scope="technical_seen_roots_only")
def validate(rows,keys,m):
    if m!=manifest(rows,keys):raise ValueError("manifest mismatch")
    ids=[r["case_id"] for r in rows]
    if len(ids)!=126 or len(set(ids))!=126:raise ValueError("invalid plan IDs")
    if Counter((r["model"],r["block"],r["arm"]) for r in rows)!=Counter((m,b,a) for m in MODELS for b in BLOCKS for a in B_ARMS):raise ValueError("plan factor mismatch")
    if keys!=oracle_rows(rows):raise ValueError("oracle mismatch")
    for r in rows:
        expected=dict(model=MODELS[r["model"]],messages=[dict(role="user",content=prompt(r["block"],r["arm"]))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)
        if r["payload"]!=expected or r["root"]!=("fictional_blue_disk" if r["block"] in DISK else r["block"]):raise ValueError("plan payload mismatch")
def decode(raw):
    """Independent answer parsing: empty think wrapper allowed; no nonempty reasoning or rounding."""
    if not isinstance(raw,str):return None
    s=raw.strip()
    s=re.sub(r"^<think>\s*</think>\s*","",s,count=1)
    if not re.fullmatch(r"Probability: (?:0\.[0-9]{2}|1\.00)",s):return None
    return F(s.split(": ")[1])
def from_http(row,raw):
    """Evidence from HTTP bytes, not cached score or answer-body fields."""
    d=strict_json(raw)
    if not isinstance(d.get("choices"),list) or len(d["choices"])!=1:raise ValueError("invalid raw choice")
    c=d["choices"][0]
    if d.get("model")!=row["payload"]["model"] or c["message"].get("role")!="assistant":raise ValueError("raw model mismatch")
    cache=d.get("usage",{}).get("prompt_tokens_details",{}).get("cached_tokens")
    cache2=d.get("timings",{}).get("cache_n")
    if type(cache) is not int or type(cache2) is not int or cache!=0 or cache2!=0:
        return dict(case_id=row["case_id"],status="technical_error",text=c["message"].get("content"),reason="cache_or_missing_telemetry")
    if c.get("finish_reason")!="stop":
        return dict(case_id=row["case_id"],status="technical_error",text=c["message"].get("content"),reason="non_stop")
    return dict(case_id=row["case_id"],status="ok",text=c["message"].get("content"),reason=None)
def replay(rows):
    """Historical adapter; new case IDs are explicitly post hoc, not original dispatch IDs."""
    lookup={(r["model"],r["block"],r["arm"]):r for r in rows}; result=[]; source={}; original_ids=set(); mapping=[]
    for tag,name in RECEIPTS.items():
        raw=(BASE/"evidence"/name).read_bytes();source[name]=sha(raw); d=strict_json(raw)
        for run in d["runs"]:
            model=run["metadata"]["model"]
            for x in run["rows"]:
                block=x["root"] if tag=="transfer" else ("disk_prior_"+run["metadata"]["prior"].split(".")[1] if tag=="disk_prior" else tag)
                arm=x["arm"] if tag=="transfer" else x["label"]
                rr=lookup[model,block,arm]
                if x["request"]!=rr["payload"]:raise ValueError("replay request differs from factor ledger")
                orig=x["dispatch_id"]
                if orig in original_ids:raise ValueError("duplicate historical dispatch")
                original_ids.add(orig)
                b=base64.b64decode(x["http"]["base64"],validate=True)
                if sha(b)!=x["http"]["sha256"]:raise ValueError("raw receipt hash mismatch")
                observed=from_http(rr,b)
                if observed["text"]!=x["observation"]["raw_text"]:raise ValueError("raw observation mismatch")
                result.append(observed);mapping.append(dict(case_id=rr["case_id"],original_dispatch_id=orig,receipt=name,raw_sha256=sha(b)))
    return result,source,mapping
def grade(rows,keys,m,observed):
    validate(rows,keys,m)
    expected={r["case_id"]:r for r in rows}; truth={k["case_id"]:k for k in keys}; obs={}
    for x in observed:
        if set(x)!={"case_id","status","text","reason"} or x["case_id"] not in expected or x["case_id"] in obs:raise ValueError("unexpected/duplicate observation")
        if x["status"] not in ("ok","technical_error","refusal") or (x["status"]=="ok")!=(x["reason"] is None):raise ValueError("bad observation status")
        obs[x["case_id"]]=x
    counts=Counter(eligible=len(rows),parsed=0,valid=0,correct=0,logit_usable=0); nulls=Counter(); logit_nulls=Counter(); blocks={}; ledger=[]
    for r in rows:
        k=r["case_id"];x=obs.get(k); v=None; reason=None
        if not x:reason="not_observed"
        elif x["status"]!="ok":reason=x["status"]
        else:
            v=decode(x["text"])
            if v is None:reason="invalid_format"
            else:
                counts["parsed"]+=1
                if v%STEP:reason="off_grid"
                else:
                    counts["valid"]+=1
                    counts["correct"]+=v==F(truth[k]["grid"])
        if reason:nulls[reason]+=1;logit_nulls[reason]+=1
        elif v in (0,1):logit_nulls["boundary"]+=1
        else:counts["logit_usable"]+=1
        item=dict(case_id=k,model=r["model"],block=r["block"],arm=r["arm"],value=None if v is None else str(v),valid=reason is None,null_reason=reason,technical_detail=x["reason"] if x else None,correct=None if reason else v==F(truth[k]["grid"]))
        ledger.append(item);blocks.setdefault((r["model"],r["block"]),{})[r["arm"]]=item
    assert counts["valid"]+sum(nulls.values())==counts["eligible"]
    assert counts["logit_usable"]+sum(logit_nulls.values())==counts["eligible"]
    reports=[]
    for (model,b),rs in sorted(blocks.items()):
        p=prior(b); ctl={k:rs[k] for k in CONTROL}; compat={k:(r["correct"] if r["valid"] else None) for k,r in ctl.items()}
        n=sum(x is True for x in compat.values()); all_compatible=n==len(CONTROL)
        available=[F(x["value"]) for x in ctl.values() if x["value"] is not None]
        valid_vals={k:F(r["value"]) for k,r in rs.items() if r["valid"] and F(r["value"]) not in (0,1)}
        # gT depends only on the two true observations; C instability does not erase it.
        g=None
        if {"T+","T-"}<=valid_vals.keys():
            Lp=F(oracle_for(b,"T+")[2]);Lm=F(oracle_for(b,"T-")[2]); g=contrast(valid_vals,{"T+":.5,"T-":-.5},(logit(Lp/(1+Lp))-logit(Lm/(1+Lm)))/2)
        r0={k:contrast(valid_vals,{k:1.},logit(p)+logit(F(oracle_for(b,k)[2])/(1+F(oracle_for(b,k)[2])))) for k in B_ARMS[:6] if k in valid_vals}
        bt0=None
        if {"T+","T-"}<=valid_vals.keys():
            Lp=F(oracle_for(b,"T+")[2]);Lm=F(oracle_for(b,"T-")[2]); ideal_b=(logit(Lp/(1+Lp))+logit(Lm/(1+Lm)))/2
            bt0=contrast(valid_vals,{"T+":.5,"T-":.5},logit(p)+ideal_b)
        rc=None;btc=None
        if set(CONTROL)<=valid_vals.keys():
            if {"T+","T-"}<=valid_vals.keys():btc=contrast(valid_vals,{"T+":.5,"T-":.5,**dict.fromkeys(CONTROL,-1/3)},ideal_b)
            rc={k:contrast(valid_vals,{k:1.,**dict.fromkeys(CONTROL,-1/3)},logit(F(oracle_for(b,k)[2])/(1+F(oracle_for(b,k)[2])))) for k in B_ARMS[:6] if k in valid_vals}
        reports.append(dict(model=model,block=b,control_compatible=compat,n_compat=n,m_C=len(CONTROL),control_all_compatible=all_compatible,control_state="stable" if all_compatible else "control_unstable",control_spread=None if len(available)!=3 else str(max(available)-min(available)),max_abs_error=None if len(available)!=3 else str(max(abs(q-p) for q in available)),max_abs_logit_dC=None if len(available)!=3 or any(q in (0,1) for q in available) else max(abs(logit(q)-logit(p)) for q in available),gT_residual=g,bT_prior_residual=bt0,bT_control_residual=btc,r0_descriptive=r0,rC_descriptive=rc,rC_scientific_eligible=False,control_relative_interpretation="descriptive_only" if all_compatible else "control_unstable"))
    return dict(scope="technical_only",scientific_acceptance=False,counts=dict(counts),null_by_reason=dict(nulls),logit_null_by_reason=dict(logit_nulls),ledger=ledger,blocks=reports)
def oracle_for(b,a):
    if b in DISK:return b_oracle(prompt(b,a))
    return transfer_oracle(prompt(b,a))[2:]
def build():
    rows=plan(20261223,"b-replay-dev01"); keys=oracle_rows(rows);m=manifest(rows,keys)
    observed,source,mapping=replay(rows);score=grade(rows,keys,m,observed)
    return dict(replay_not_preregistered=True,new_model_calls=0,sources=source,manifest=m,plan=rows,oracle=keys,replay_mapping=mapping,score=score)
if __name__=="__main__":
    d=build()
    # Separate physical files for private plan, private oracle, public requests; hashes in receipt.
    artifacts={}
    for name,rows in (("plan",d["plan"]),("oracle",d["oracle"]),("requests",projection(d["plan"]))):
        path=BASE/f"evidence/v36_b_runner_dev01_{name}.jsonl"
        raw=b"".join(canonical(r)+b"\n" for r in rows)
        with path.open("xb") as f:f.write(raw)
        artifacts[name]={"path":path.name,"sha256":sha(raw),"rows":len(rows)}
    d["physical_artifacts"]=artifacts
    with (BASE/"evidence/v36_b_runner_replay_dev01_2026-12-23.json").open("w",encoding="utf8") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print(d["score"]["counts"],d["score"]["null_by_reason"])

