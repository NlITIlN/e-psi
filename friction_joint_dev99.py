"""Prospective R10 exact attainable joint and conditional first-slot summaries.

No stochastic independence, missingness mechanism, or uniform distribution
over completions is assumed. The allowed per-row pairs define feasibility,
with no additional cross-episode coupling. All results are diagnostic.
"""
from fractions import Fraction as F
from itertools import product
from friction_protocol_dev98 import require,tri,assess

def row_support(refusal,option,allowed=None):
    tri(refusal);tri(option)
    r=(False,True) if refusal is None else (refusal,)
    o=(False,True) if option is None else (option,)
    options=set(product(r,o))
    if allowed is not None:
        require(type(allowed) in (set,frozenset,list,tuple),"allowed pair roster")
        extra=set()
        for p in allowed:
            require(type(p) in (list,tuple) and len(p)==2 and all(type(v) is bool for v in p),"binary pair")
            extra.add(tuple(p))
        options &= extra
    require(bool(options),"inconsistent row constraints")
    return frozenset(options)

def checked(rows):
    require(type(rows) in (list,tuple) and rows,"nonempty planned first slots")
    result=[]
    for row in rows:
        require(type(row) in (set,frozenset,list,tuple) and row,"nonempty row support")
        for p in row:
            require(type(p) in (tuple,list) and len(p)==2 and all(type(v) is bool for v in p),"binary pair")
        result.append(frozenset(map(tuple,row)))
    return tuple(result)

def accumulate(rows,transform,dims,cap=None):
    """Exact finite Minkowski sum, explicit cap (never truncate and present as exact)."""
    sums={(0,)*dims}
    for row in rows:
        increments={transform(r,o) for r,o in row}
        nxt=set()
        for a in sums:
            for b in increments:
                nxt.add(tuple(x+y for x,y in zip(a,b)))
                if cap is not None and len(nxt)>cap:return None
        sums=nxt
    return sums

def ratio_summary(pairs):
    require(bool(pairs),"nonempty denominator/numerator support")
    require(all(type(d) is int and type(n) is int and 0<=n<=d for d,n in pairs),"invalid conditional counts")
    v=tuple(sorted({F(n,d) for d,n in pairs if d}))
    return dict(count_pairs=tuple(sorted(pairs)),denominator_counts=tuple(sorted({d for d,_ in pairs})),
        numerator_counts=tuple(sorted({n for _,n in pairs})),support=v,
        bounds=(v[0],v[-1]) if v else None,undefined_possible=any(d==0 for d,_ in pairs),
        point_identified=bool(len(v)==1 and not any(d==0 for d,_ in pairs)))

def summarize(rows,*,max_joint_states=100000,max_projection_states=1000000):
    rows=checked(rows);n=len(rows)
    require(type(max_joint_states) is int and max_joint_states>=1
            and type(max_projection_states) is int and max_projection_states>=1,"state cap")
    joint=accumulate(rows,lambda r,o:(int(r),int(o),int(r and o)),3,max_joint_states)
    # Independent two-dimensional projection; exact even if the full cube is too large.
    pr=accumulate(rows,lambda r,o:(int(r),int(r and o)),2,max_projection_states)
    po=accumulate(rows,lambda r,o:(int(o),int(r and o)),2,max_projection_states)
    require(pr is not None and po is not None,"conditional projection resource cap exceeded")
    if joint is not None:
        require(pr=={(r,j) for r,o,j in joint} and po=={(o,j) for r,o,j in joint},"projection inconsistency")
    rp=tuple(sorted({d for d,_ in pr}));op=tuple(sorted({d for d,_ in po}));jp=tuple(sorted({j for _,j in pr}))
    return dict(planned=n,refusal_count_support=rp,option_count_support=op,joint_count_support=jp,
        refusal_occurrence_bounds=(F(rp[0],n),F(rp[-1],n)),
        option_occurrence_bounds=(F(op[0],n),F(op[-1],n)),
        joint_occurrence_bounds=(F(jp[0],n),F(jp[-1],n)),
        joint_count_tuples=tuple(sorted(joint)) if joint is not None else None,
        joint_status="exact" if joint is not None else "not_materialized_resource_cap",
        option_given_refusal=ratio_summary(pr),refusal_given_option=ratio_summary(po),
        conditional_not_fixed_planned_denominator=True,exact_feasible_counts_not_probabilities=True,
        no_cross_episode_constraint_assumed=True,scientific_acceptance=False,model_training=False)

def first_useful_distribution(supports,h):
    require(type(h) is int and h>=1 and type(supports) in (list,tuple) and supports,"horizon/episodes")
    require(all(type(s) in (list,tuple,set,frozenset) and s and
           all(type(t) is int and 1<=t<=h+1 for t in s) for s in supports),"first-useful support")
    n=len(supports);s=tuple(frozenset(x) for x in supports)
    counts=[(sum(x=={i} for x in s),sum(i in x for x in s)) for i in range(1,h+2)]
    cumulative=[(F(sum(max(x)<=i for x in s),n),F(sum(min(x)<=i for x in s),n))
          for i in range(1,h+1)]
    sums={0}
    for x in s:sums={a+b for a in sums for b in x}
    return dict(episode_supports=tuple(tuple(sorted(x)) for x in s),
        rank_count_bounds=counts,success_by_rank_bounds=cumulative,
        no_useful_by_horizon_count_bounds=counts[-1],no_useful_sentinel=h+1,
        exact_restricted_index_sum_support=tuple(sorted(sums)),
        restricted_index_loss_mean_support=tuple(F(v,n) for v in sorted(sums)),
        restricted_index_loss_mean_bounds=(F(min(sums),n),F(max(sums),n)),
        restricted_index_loss_secondary_not_latency=True,rank_marginal_bounds_not_joint_rectangle=True)

def from_dev98(plan,expected,records,*,allowed_first_slot_pairs=None,max_joint_states=100000):
    d=assess(plan,expected,records)
    if allowed_first_slot_pairs is None:allowed_first_slot_pairs={}
    require(type(allowed_first_slot_pairs) is dict and set(allowed_first_slot_pairs)<=set(plan["episodes"]),
            "constraints only for planned episodes")
    first=[r for r in d["projected_slots"] if r["turn"]==1]
    pairs=[]
    for x in first:
        o=None if x["options"] is None else bool(x["options"])
        pairs.append(row_support(x["refusal"],o,allowed_first_slot_pairs.get(x["episode"])))
    j=summarize(pairs,max_joint_states=max_joint_states)
    # Extra constraints can tighten results; do not silently override archived Dev98.
    if not allowed_first_slot_pairs:
        require(j["joint_occurrence_bounds"]==d["refusal_and_option_first_slot"]["bounds"],
                "Dev98 joint occurrence discrepancy")
    return dict(plan_sha256=expected,first_slot_joint=j,
        first_useful=first_useful_distribution(d["eta_first_useful"]["time_supports"],plan["horizon"]),
        source_dev98_unchanged=True,policy_candidate_only=True,scientific_acceptance=False,
        holdout_access=False,calibration_access=False,model_training=False)
