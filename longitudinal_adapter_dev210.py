"""Prospective synthetic P0-R11 longitudinal plan adapter. No historical ID mapping."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod
from static_adapter_dev207 import sha,serial
from trajectory_dev21 import deltas,sub,half_l1,convergence
def need(ok,msg):
    if not ok:raise ValueError(msg)
def validate(p):
    need(set(p)=={"schema","axes","horizon","units","max_delta_paths"} and p["schema"]=="dev210_fictional_longitudinal_v1","plan schema")
    ax=p["axes"];T=p["horizon"];cap=p["max_delta_paths"]
    need(type(ax) is list and 1<=len(ax)<=4 and all(type(x) is str and x.startswith("fictional-") for x in ax) and len(set(ax))==len(ax),"axis roster")
    need(type(T) is int and 1<=T<=6 and type(cap) is int and 1<=cap<=20000,"horizon/cap")
    need(type(p["units"]) is list and 2<=len(p["units"])<=12,"bounded synthetic population")
    units={}
    for u in p["units"]:
        need(set(u)=={"id","arm"} and type(u["id"]) is str and u["id"].startswith("fictional-unit-") and u["id"] not in units and u["arm"] in ("treatment","control"),"unit roster")
        units[u["id"]]=u["arm"]
    need(set(units.values())=={"treatment","control"},"both arms required")
    return ax,T,cap,units
def analyze(p,responses,pin):
    need(sha(p)==pin,"plan digest")
    ax,T,cap,units=validate(p);obs={}
    for r in responses:
        need(set(r)=={"unit","turn","status","category"},"response fields")
        u,t=r["unit"],r["turn"];s,c=r["status"],r["category"]
        need(u in units and type(t) is int and 1<=t<=T and (u,t) not in obs,"unknown/duplicate unit turn")
        need(s in ("observed","missing","attrited","refusal","outside"),"status")
        need((c in ax) if s=="observed" else c is None,"category/status")
        obs[(u,t)]=(s,c)
    # Attrition is an absorbing administrative status. Missing visits alone
    # do not mark attrition. Latent categorical outcomes remain unrestricted.
    effective={}
    for u in units:
        dropped=False
        for t in range(1,T+1):
            v=obs.get((u,t))
            if dropped:
                need(v is None or v==("attrited",None),"response after terminal attrition")
                effective[(u,t)]=v if v else ("after_attrition_unobserved",None)
            else:
                effective[(u,t)]=v if v else ("not_observed",None)
                if v and v[0]=="attrited":dropped=True
    groups=[];states=[];complete=True
    for t in range(1,T+1):
        turn={}
        for arm in ("treatment","control"):
            cohort=[u for u in units if units[u]==arm];n=len(cohort);c=Counter(effective[(u,t)] for u in cohort)
            counts=tuple(c[("observed",a)] for a in ax);known=sum(counts);missing=n-known
            statuses={s:c[(s,None)] for s in ("missing","attrited","refusal","outside","not_observed","after_attrition_unobserved")}
            need(sum(statuses.values())==missing,"status mass")
            complete &= missing==0
            bounds=[(F(x,n),F(x+missing,n)) for x in counts]
            turn[arm]=dict(planned=n,observed_counts=counts,unresolved=missing,status_counts=statuses,planned_category_bounds=bounds,observed_conditional=tuple(F(x,known) for x in counts) if known else None)
        groups.append(turn)
        states.append(deltas((turn["treatment"]["observed_counts"],turn["treatment"]["unresolved"]),(turn["control"]["observed_counts"],turn["control"]["unresolved"])))
    count=prod(map(len,states))
    # Make the complete joint support or no support; never silently truncate.
    joint=None;primary=None
    if count<=cap:
        joint=[]
        for path in product(*(sorted(s) for s in states)):
            net=sub(path[-1],path[0]);av=sum((half_l1(sub(b,a)) for a,b in zip(path,path[1:])),F(0))/(T-1) if T>1 else None
            if av is not None:need(0<=half_l1(net)<=av*(T-1)<=2*(T-1),"triangle/range")
            conv=convergence(half_l1(path[0]),half_l1(path[-1]))
            joint.append(dict(delta_path=path,net=net,path_mean=av,convergence=conv))
        if complete:
            need(len(joint)==1,"closed plan unique result")
            primary=joint[0]
    return dict(plan_sha=pin,orientation="treatment-minus-control",axes=ax,horizon=T,cohort_sizes={a:list(units.values()).count(a) for a in ("treatment","control")},turns=groups,delta_path_count=count,path_cap=cap,joint_complete=joint is not None,joint_paths=joint,primary=primary,primary_null_reason=None if primary is not None else ("resource_cap" if joint is None else "unresolved_categorical_state"),scientific_admission=False,historical_test_recovered=False,transition_constraints_assumed=False)
def fixture():
    p=dict(schema="dev210_fictional_longitudinal_v1",axes=["fictional-a","fictional-b"],horizon=3,units=[dict(id="fictional-unit-t",arm="treatment"),dict(id="fictional-unit-c",arm="control")],max_delta_paths=100)
    rr=[]
    for unit,seq in [("fictional-unit-t",["fictional-a","fictional-b","fictional-a"]),("fictional-unit-c",["fictional-a","fictional-a","fictional-a"])]:
        rr.extend(dict(unit=unit,turn=t,status="observed",category=v) for t,v in enumerate(seq,1))
    return p,rr
