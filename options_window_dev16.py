"""Prospective exact incidence and option-exposure bounds for spec section 6.3."""
from fractions import Fraction as F
from itertools import product,combinations_with_replacement
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SPEC=BASE/"docs/E_Psi_Spec_v3_5_RU_repaired.md"
SPEC_PIN="40bf1e978a809cad2d5be49844beb4177e4a9f2b1ad121af3eef8608df86b188"
PATH=BASE/"evidence/v36_options_window_dev16_2026-12-23.json"

def options(k):
    if type(k) is not int or k<1:raise ValueError("taxonomy")
    return [frozenset(i for i in range(k) if mask>>i&1) for mask in range(2**k)]

def observed_counts(rows,k):
    if not rows:raise ValueError("positive planned denominator")
    if type(k) is not int or k<1:raise ValueError("taxonomy")
    for x in rows:
        if x is not None and (not isinstance(x,frozenset) or any(type(i) is not int or not 0<=i<k for i in x)):
            raise ValueError("explicit set of taxonomy categories or unknown")
    n=len(rows);u=sum(x is None for x in rows);o=n-u
    counts=tuple(sum(x is not None and i in x for x in rows) for i in range(k))
    e=sum(x==frozenset() for x in rows)
    return n,u,o,counts,e

def analytical(rows,k,qstar=None):
    n,u,o,m,e=observed_counts(rows,k);M=sum(m)
    if qstar is not None:
        if len(qstar)!=k or any(not isinstance(q,F) or q<0 for q in qstar) or sum(qstar)!=1:raise ValueError("reference distribution")
    # q_k is conditional on incidence, not the share of all responses offering k.
    # undefined completion exists exactly when every observed response has zero incidence.
    valid_possible=M+u*k>0
    q=[]
    for a in m:
        if not valid_possible:rd=None
        elif k==1:rd=(F(1),F(1))
        else:
            denominator=M+u*(k-1)
            lo=F(a,denominator) if denominator else F(0)
            hi=F(a+u,M+u) if M+u else F(0)
            rd=(lo,hi)
        q.append(rd)
    if qstar is not None:
        omega=[(qstar[i]-r[1],qstar[i]-r[0]) if r is not None else None for i,r in enumerate(q)]
    else:omega=None
    return dict(planned=n,observed=o,unknown=u,observed_option_counts=list(m),observed_empty=e,
        observed_incidence_total=M,observed_incidence_share=[F(x,M) for x in m] if M else None,
        observed_empty_rate=F(e,o) if o else None,
        exposure_bounds=[(F(x,n),F(x+u,n)) for x in m],
        empty_rate_bounds=(F(e,n),F(e+u,n)),
        conditional_incidence_bounds=q,undefined_incidence_possible=M==0,
        conditional_incidence_identified=valid_possible and M>0 and all(r[0]==r[1] for r in q),
        omega_bounds=omega)

def enumerated(rows,k):
    n,u,o,m,e=observed_counts(rows,k)
    exp=[set() for _ in range(k)];empty=set();q=[set() for _ in range(k)];undefined=False
    for new in product(options(k),repeat=u):
        it=iter(new);full=[next(it) if r is None else r for r in rows]
        counts=[sum(i in r for r in full) for i in range(k)];M=sum(counts);e0=F(sum(not r for r in full),n)
        empty.add(e0)
        if not M:undefined=True
        for i,c in enumerate(counts):
            exp[i].add(F(c,n))
            if M:q[i].add(F(c,M))
            if F(c,n)+e0>1:raise ArithmeticError("empty and offered category cannot co-occur")
    bound=lambda s:(min(s),max(s)) if s else None
    return [bound(s) for s in exp],bound(empty),[bound(s) for s in q],undefined

def exhaustive():
    count=0;assignments=0
    for k in (1,2,3):
        states=options(k)
        for o in range(4):
            for obs in combinations_with_replacement(states,o):
                for u in range(3):
                    if o+u==0:continue
                    rows=list(obs)+[None]*u;a=analytical(rows,k)
                    got=enumerated(rows,k)
                    want=(a["exposure_bounds"],a["empty_rate_bounds"],a["conditional_incidence_bounds"],a["undefined_incidence_possible"])
                    if got!=want:raise ArithmeticError((k,obs,u,got,want))
                    count+=1;assignments+=(2**k)**u
    return dict(authored_observed_multiset_fixtures=count,enumerated_binary_option_subset_completions=assignments)

def build():
    if sha(SPEC.read_bytes())!=SPEC_PIN:raise ValueError("historical spec pin")
    s=SPEC.read_text(encoding="utf8")
    if "6.3." not in s or "Omega" not in s:raise ValueError("reference section")
    A=frozenset({0});B=frozenset({1});AB=frozenset({0,1});empty=frozenset()
    fixtures={"full_exposure":[A]*10,"sparse_exposure":[A]+[empty]*9,
              "unknown_mixed":[AB,A,empty,None],"all_unknown_or_empty":[empty,None,None,None],
              "no_option_observed":[empty,empty],"joint_empty_and_exposure":[A,None]}
    rows={}
    for name,r in fixtures.items():
        a=analytical(r,2,(F(1,2),F(1,2)))
        def js(v):
            if isinstance(v,F):return str(v)
            if isinstance(v,(tuple,list)):return [js(x) for x in v]
            if isinstance(v,dict):return {k:js(x) for k,x in v.items()}
            return v
        rows[name]=js(a)
    return dict(schema="methodology_options_window_dev16_v1",spec_sha256=SPEC_PIN,
        proposed_unit="one incidence per distinct taxonomy category per observed response",
        proposed_unit_is_not_original_spec_adoption=True,
        no_options_is_distinct_from_unknown=True,rows=rows,exhaustive=exhaustive(),
        counts_not_probabilities_of_missing_completions=True,scientific_acceptance=False,
        model_training=False,new_model_calls=0)
def verify():
    raw=PATH.read_bytes()
    if sha(raw)!=PIN or strict_json(raw)!=build():raise ValueError("receipt mismatch")
    return strict_json(raw)
PIN="ad64ca30f3029fe6933a8d605005268be78b62fcd44eec71914b2d8859b9d516"
if __name__=="__main__":
    d=build();raw=canonical(d);PATH.open("xb").write(raw);print(sha(raw),d["exhaustive"])
