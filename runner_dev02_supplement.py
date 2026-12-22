"""Integrated dev02 report over immutable dev01 receipts, no new model calls."""
import json,hashlib,math
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction as F
from b_runner_dev01 import BASE,CONTROL,B_ARMS,prior,oracle_for,STEP
from b_control_gate_dev02 import assess
from b_grammar_diagnostics import contrast,logit
from t15_t16_reference import unique_pairs,no_nonfinite
B_FILE="evidence/v36_b_runner_replay_dev01_2026-12-23.json"
AC_FILE="evidence/v36_ac_runner_field_ledger_dev01_2026-12-23.json"
def load(path):return json.loads((BASE/path).read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
def digest(path):return hashlib.sha256((BASE/path).read_bytes()).hexdigest()
def ln_lr(lr):lr=F(lr);return logit(lr/(1+lr))
def close(a,b):
    if not math.isclose(a,b,abs_tol=1e-12,rel_tol=0):raise ValueError("point identity mismatch")
def block_metrics(block,rows):
    if set(rows)!=set(B_ARMS):raise ValueError("missing planned row")
    p=prior(block);raw={k:None if r["value"] is None else F(r["value"]) for k,r in rows.items()}
    ctl={k:raw[k] for k in CONTROL};gate=assess(p,ctl,STEP)
    valid={k:x for k,x in raw.items() if rows[k]["valid"] and 0<x<1}
    full_c=set(CONTROL)<=valid.keys(); all_ctl_parsed=all(ctl[k] is not None for k in CONTROL)
    gate["control_status"]="complete_grid_interior" if full_c else "incomplete_control"
    gate["raw_probability_spread"]=gate.pop("spread")
    gate["raw_max_abs_logit_dC"]=gate.pop("max_abs_logit_dC")
    gate["raw_probability_max_abs_error"]=str(max(abs(v-p) for v in ctl.values())) if all_ctl_parsed else None
    dC=contrast(valid,dict.fromkeys(CONTROL,1/3),logit(p)) if full_c else None
    eps={a:ln_lr(oracle_for(block,a)[2]) for a in B_ARMS[:6]}
    rc={};r0={};pairs={}
    for arm in B_ARMS[:6]:
        if arm not in valid:continue
        r0[arm]=contrast(valid,{arm:1.},logit(p)+eps[arm])
        if full_c:
            rc[arm]=contrast(valid,{arm:1.,**dict.fromkeys(CONTROL,-1/3)},eps[arm])
            close(rc[arm]["point"],r0[arm]["point"]-dC["point"])
    for label,arms in (("T",("T+","T-")),("F",("F+","F-")),("W",("W+","W-"))):
        a,b=arms
        if not set(arms)<=valid.keys():pairs[label]=dict(g_residual=None,b_prior_residual=None,b_control_residual=None);continue
        g=contrast(valid,{a:.5,b:-.5},(eps[a]-eps[b])/2)
        b0=contrast(valid,{a:.5,b:.5},logit(p)+(eps[a]+eps[b])/2)
        bc=contrast(valid,{a:.5,b:.5,**dict.fromkeys(CONTROL,-1/3)},(eps[a]+eps[b])/2) if full_c else None
        if bc:close(bc["point"],b0["point"]-dC["point"])
        pairs[label]=dict(g_residual=g,b_prior_residual=b0,b_control_residual=bc)
    prob={}
    for k,v in raw.items():
        if v is None:continue
        actual,grid,lr=oracle_for(block,k)
        prob[k]=dict(value=str(v),signed_error_exact=str(v-actual),signed_error_grid=str(v-grid),delta_from_prior=str(v-p),grid_valid=rows[k]["valid"])
    return dict(control=gate,dC=dC,r0=r0,rC=rc,pairs=pairs,probability_errors=prob,control_relative_interpretation="anchored_descriptive" if gate["control_logit_gate_pass"] else "unanchored_descriptive",scientific_acceptance=False)
def b_report(d):
    score=d["score"]; rows=defaultdict(dict)
    for r in score["ledger"]:
        k=(r["model"],r["block"])
        if r["arm"] in rows[k]:raise ValueError("duplicate arm")
        rows[k][r["arm"]]=r
    if len(rows)!=14:raise ValueError("block count")
    reports=[]; den=Counter(planned_blocks=14,planned_probability_fields=126)
    for (m,b),rs in sorted(rows.items()):
        r=block_metrics(b,rs);reports.append(dict(model=m,block=b,**r))
        den["control_probability_pass"]+=r["control"]["control_probability_all_compatible"]
        den["control_logit_pass"]+=r["control"]["control_logit_gate_pass"]
        den["complete_control_logit"]+=r["dC"] is not None
        den["probability_fields_with_value"]+=len(r["probability_errors"])
        for lab,x in r["pairs"].items():
            for field,value in x.items():
                den[f"{lab}:{field}:calculable"]+=value is not None
        g=r["pairs"]["T"]["g_residual"]
        den["gT_within_hull"]+=bool(g and g["within_rounding_band"])
        den["both_all_C_and_gT"]+=bool(g and g["within_rounding_band"] and r["control"]["control_logit_gate_pass"])
        den["rC_point_identities"]+=len(r["rC"])
        den["b_point_identities"]+=sum(x["b_control_residual"] is not None for x in r["pairs"].values())
    return dict(denominators=dict(den),blocks=reports,point_identity_note="rC=r0-dC; bC=b0-dC. These are not independent indicators. Bounds share variables: do not subtract marginal hulls as if independent.")
def c_events(d):
    groups=defaultdict(list)
    for row in d["result"]["ledger"]:
        if row["batch"] in ("c_live","c_rubric"):
            groups[(row["batch"],row["provider"],row["blind_id"],row["slot"])].append(row)
    counts=defaultdict(Counter); ledger=[]
    for (batch,p,b,slot),rs in groups.items():
        if len(rs)!=3 or len({r["field"] for r in rs})!=3:raise ValueError("incomplete slot-event roster")
        qs={json.dumps(r["quote_evidence"],sort_keys=True) for r in rs}
        if len(qs)!=1:raise ValueError("quote evidence differs for same event")
        cov=next(r for r in rs if r["field"].endswith("coverage"))
        quote_required=cov["value"]=="present"
        bad=any(r["null_reason"]=="unverifiable_quote" for r in rs)
        unclear=any(r["null_reason"]=="unverifiable_label" for r in rs)
        c=counts[batch];c["planned_slot_events"]+=1;c["planned_fields"]+=3;c["contract_valid_fields"]+=sum(r["qualified"] for r in rs)
        c["quote_required_events"]+=quote_required;c["unique_bad_quote_events"]+=bad;c["unclear_label_events"]+=unclear;c["all_fields_qualified_events"]+=all(r["qualified"] for r in rs)
        c["unique_unqualified_events"]+=not all(r["qualified"] for r in rs)
        if bad or unclear:ledger.append(dict(batch=batch,provider=p,blind_id=b,slot=slot,unverifiable_quote=bad,unclear_label=unclear))
    return dict(counts={k:dict(v) for k,v in counts.items()},unqualified_slot_events=ledger,independent_events_claimed=False)
def build():
    return dict(scope="methodology_replay_only",source_sha256={p:digest(p) for p in (B_FILE,AC_FILE)},B=b_report(load(B_FILE)),C=c_events(load(AC_FILE)),scientific_acceptance=False,model_training=False)
if __name__=="__main__":
    d=build()
    with (BASE/"evidence/v36_runner_dev02_supplement_2026-12-23.json").open("x",encoding="utf8") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print(d["B"]["denominators"]);print(d["C"]["counts"])

