"""Prospective P0-R09 adapter: synthetic frozen row/stratum plan to exact static/OLS output.
Not historical T10 or scientific/production adoption."""
import hashlib,json
from fractions import Fraction as F
from collections import Counter
def sha(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def frac(x):
    need(type(x) is str,"exact rational string")
    v=F(x);need(str(v)==x,"canonical fraction");return v
def validate_plan(p):
    need(set(p)=={"schema","axes","strata","weights","target","slots"} and p["schema"]=="dev207_fictional_static_plan_v1","plan schema")
    ax=p["axes"];st=p["strata"];need(isinstance(ax,list) and ax and all(type(x) is str and x.startswith("fictional-") for x in ax) and len(set(ax))==len(ax),"axis roster")
    need(isinstance(st,list) and st and all(type(x) is str and x.startswith("fictional-") for x in st) and len(set(st))==len(st),"stratum roster")
    need(set(p["weights"])==set(st),"weight roster");w={s:frac(p["weights"][s]) for s in st}
    need(min(w.values())>=0 and sum(w.values())==1,"weights")
    need(type(p["target"]) is list and len(p["target"])==len(ax),"target size")
    target=tuple(map(frac,p["target"]));need(min(target)>=0 and sum(target)==1,"target distribution")
    expected={(r,s) for r in ["baseline"]+ax for s in st}
    slots={}
    for row in p["slots"]:
        need(set(row)=={"id","row","stratum"},"slot schema")
        i=row["id"];need(type(i) is str and i.startswith("fictional-slot-") and i not in slots,"slot identity")
        need((row["row"],row["stratum"]) in expected,"slot location")
        slots[i]=(row["row"],row["stratum"])
    need(set(slots.values())==expected,"all planned row x stratum cells required")
    return ax,st,w,target,slots
def measure(p,responses,trusted_plan_sha):
    need(sha(p)==trusted_plan_sha,"plan pin")
    ax,st,w,target,slots=validate_plan(p)
    obs={}
    for r in responses:
        need(set(r)=={"id","status","category"},"response schema")
        need(r["id"] in slots and r["id"] not in obs,"unexpected or duplicate response")
        status=r["status"];cat=r["category"]
        need(status in ("valid","refusal","outside","unknown"),"status")
        need((cat in ax) if status=="valid" else cat is None,"category/status")
        obs[r["id"]]=(status,cat)
    groups={}
    for row in ["baseline"]+ax:
        for s in st:
            ids=[i for i,rs in slots.items() if rs==(row,s)]
            n=len(ids);counts=Counter(obs.get(i,("unknown",None)) for i in ids)
            v=tuple(counts[("valid",x)] for x in ax);m=sum(v);u=counts[("unknown",None)]
            groups[(row,s)]=dict(planned=n,valid_counts=v,refusal=counts[("refusal",None)],outside=counts[("outside",None)],unknown=u,conditional_observed=tuple(F(x,m) for x in v) if m else None)
    allrows={}
    for row in ["baseline"]+ax:
        gs=[groups[(row,s)] for s in st];n=sum(g["planned"] for g in gs);v=tuple(sum(g["valid_counts"][j] for g in gs) for j in range(len(ax)))
        valid=sum(v)
        unresolved=any(w[s]>0 and (g["unknown"] or g["conditional_observed"] is None) for s,g in zip(st,gs))
        q=None if unresolved else tuple(sum(w[s]*g["conditional_observed"][j] for s,g in zip(st,gs) if w[s]) for j in range(len(ax)))
        rates={k:F(sum(g[k] for g in gs),n) for k in ("refusal","outside","unknown")}
        rates["valid"]=F(valid,n);need(sum(rates.values())==1,"mass partition")
        allrows[row]=dict(groups=gs,planned=n,raw_planned_rates=rates,pooled_observed=tuple(F(x,valid) for x in v) if valid else None,standardized_complete=q)
    b=allrows["baseline"]["standardized_complete"]
    pmat=[allrows[x]["standardized_complete"] for x in ax]
    tv=None if b is None else sum(abs(x-y) for x,y in zip(b,target))/2
    proj=None;reason="unresolved_positive_weight_cell"
    if b is not None and all(x is not None for x in pmat):
        k=len(ax);h=[[F(i==j)-b[j] for j in range(k)] for i in range(k)]
        d=[[pmat[i][j]-b[j] for j in range(k)] for i in range(k)]
        norm=sum(x*x for row in h for x in row)
        reason="degenerate_basis"
        if norm:
            alpha=sum(d[i][j]*h[i][j] for i in range(k) for j in range(k))/norm
            e=[[d[i][j]-alpha*h[i][j] for j in range(k)] for i in range(k)]
            r=[[e[i][j]-e[j][i] for j in range(k)] for i in range(k)]
            lo=-min(x/(1-x) for x in b if x<1)
            proj=dict(a_ols=alpha,negative_projection=alpha<0,stochastic_lower=lo,residual=e,antisymmetric=r,clipped_alternative_diagnostic=max(lo,min(F(1),alpha)))
            reason=None
    return dict(plan_sha=trusted_plan_sha,axes=ax,strata=st,rows=allrows,b=b,pmat=pmat,tv=tv,projection=proj,projection_null_reason=reason,scientific_admission=False,historical_test_recovered=False)
def fixture():
    # The historical T10b numerical witness is independent reference, but this
    # prospective row/slot adapter is a different fixture (and no original T10).
    axes=["fictional-a","fictional-b"];strata=["fictional-s"]
    p=dict(schema="dev207_fictional_static_plan_v1",axes=axes,strata=strata,weights={strata[0]:"1"},target=["4/5","1/5"],slots=[])
    rr=[]
    for row,counts in zip(["baseline"]+axes,[(20,5),(19,6),(24,1)]):
        cats=[x for x,n in zip(axes,counts) for _ in range(n)]
        for cat in cats+[None,None]:
            i="fictional-slot-"+str(len(p["slots"]))
            p["slots"].append(dict(id=i,row=row,stratum=strata[0]))
            s="valid" if cat else ("refusal" if len(rr)%27==25 else "outside")
            rr.append(dict(id=i,status=s,category=cat))
    return p,rr
def serial(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,dict):return {k:serial(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [serial(v) for v in x]
    return x
