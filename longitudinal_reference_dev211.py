"""Independent labeled-unit completion oracle for the prospective R11 adapter."""
from fractions import Fraction as F
from itertools import product
from longitudinal_adapter_dev210 import analyze,sha

def direct(p,rows):
    # Enumerate individual latent categories, not count-vector compositions.
    axes=p["axes"]; turns=range(1,p["horizon"]+1)
    units={u["id"]:u["arm"] for u in p["units"]}
    slots=[(u,t) for t in turns for u in units]
    known={(r["unit"],r["turn"]):r["category"] for r in rows if r["status"]=="observed"}
    unknown=[s for s in slots if s not in known]
    assignment_count=len(axes)**len(unknown)
    joint=set()
    bounds={(t,a,c):set() for t in turns for a in ("treatment","control") for c in axes}
    for values in product(axes,repeat=len(unknown)):
        cats=known|dict(zip(unknown,values,strict=True))
        rates={}
        for t in turns:
            for a in ("treatment","control"):
                cohort=[u for u in units if units[u]==a]
                for c in axes:
                    v=F(sum(cats[u,t]==c for u in cohort),len(cohort))
                    rates[t,a,c]=v
                    bounds[t,a,c].add(v)
        ds=tuple(tuple(rates[t,"treatment",c]-rates[t,"control",c] for c in axes) for t in turns)
        net=tuple(ds[-1][i]-ds[0][i] for i in range(len(axes)))
        distance=lambda x: sum(abs(v) for v in x)/2
        path=(sum(abs(ds[j][i]-ds[j-1][i]) for j in range(1,len(ds)) for i in range(len(axes)))/(2*(len(ds)-1))) if len(ds)>1 else None
        convergence=(distance(ds[0])-distance(ds[-1]))/distance(ds[0]) if distance(ds[0]) else None
        joint.add((ds,net,path,convergence))
    return joint,{k:(min(v),max(v)) for k,v in bounds.items()},assignment_count

def plan(k,T,arms,cap=20000):
    return dict(schema="dev210_fictional_longitudinal_v1",axes=[f"fictional-a{i}" for i in range(k)],horizon=T,units=[dict(id=f"fictional-unit-{i}",arm=a) for i,a in enumerate(arms)],max_delta_paths=cap)

def compare(p,rows):
    reference,limits,n=direct(p,rows)
    z=analyze(p,rows,sha(p))
    assert z["delta_path_count"]==len(reference)
    for t,turn in enumerate(z["turns"],1):
        for a,g in turn.items():
            assert g["planned_category_bounds"]==[limits[t,a,c] for c in p["axes"]]
    if len(reference)>p["max_delta_paths"]:
        assert z["joint_paths"] is None and not z["joint_complete"] and z["primary"] is None
    else:
        actual={(r["delta_path"],r["net"],r["path_mean"],r["convergence"]) for r in z["joint_paths"]}
        assert actual==reference and z["joint_complete"]
        complete=len(rows)==len(p["units"])*p["horizon"] and all(r["status"]=="observed" for r in rows)
        assert (z["primary"] is not None)==complete
    return n,len(reference),z

def verify():
    cases=assignments=paths=complete=negative=0
    suites=[]
    for k,T,arms in [(2,1,("treatment","control")),(2,2,("treatment","control")),(2,3,("treatment","control")),(3,1,("treatment","control")),(3,2,("treatment","control")),(2,2,("treatment","treatment","control"))]:
        p=plan(k,T,arms);slots=[(u["id"],t) for t in range(1,T+1) for u in p["units"]]
        count=total=unique=0
        for obs in product([None]+p["axes"],repeat=len(slots)):
            rr=[dict(unit=u,turn=t,status="observed",category=c) for (u,t),c in zip(slots,obs,strict=True) if c is not None]
            n,m,z=compare(p,rr);count+=1;total+=n;unique+=m
            if z["primary"] is not None:
                complete+=1
                c=z["primary"]["convergence"];negative+=c is not None and c<0
        cases+=count;assignments+=total;paths+=unique
        suites.append(dict(axes=k,horizon=T,arms=list(arms),fixtures=count,labeled_completions=total,distinct_delta_paths=unique))
    p=plan(2,3,("treatment","control"));t,c=[u["id"] for u in p["units"]]
    # Explicit non-observed status permutations and return after a missing visit.
    def row(u,turn,status,cat=None):return dict(unit=u,turn=turn,status=status,category=cat)
    for s in ("missing","refusal","outside"):
        rr=[row(t,1,"observed",p["axes"][0]),row(t,2,s),row(t,3,"observed",p["axes"][1])]
        n,m,z=compare(p,rr);assert z["turns"][1]["treatment"]["status_counts"][s]==1
    rr=[row(t,2,"attrited")]
    n,m,z=compare(p,rr);assert z["turns"][2]["treatment"]["status_counts"]["after_attrition_unobserved"]==1
    cap_cases=0
    for cap in (1,26,27):
        q=plan(2,3,("treatment","control"),cap);n,m,z=compare(q,[]);assert m==27
        assert z["joint_complete"]==(cap>=27);cap_cases+=1
    return dict(suites=suites,fixtures=cases,labeled_completions=assignments,distinct_delta_paths_total=paths,complete_fixtures=complete,complete_negative_convergence=negative,explicit_status_controls=4,cap_controls=cap_cases,scientific_actual_n=0,historical_ids_closed=0)
if __name__=="__main__":print(verify())
