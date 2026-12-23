"""Dev100: prospective delivery and schedule alternative, not a historical redefinition."""
from fractions import Fraction as F
from itertools import product
from friction_protocol_dev98 import assess,require,tri,sha,any_tri
from friction_joint_dev99 import summarize,first_useful_distribution
from friction_dev19 import first_useful,binary_bound

DELIVERY={"observed_by_cutoff":True,"late_primary_response":False,
          "verified_no_primary_response_by_cutoff":False,
          "unknown_observation":None,"missing_planned_slot":None}
CELLS=tuple(product((False,True),repeat=2)) # (refusal,useful)
def values(x):
    tri(x)
    return (False,True) if x is None else (x,)

def triple_support(s,r,o):
    out=frozenset((a,b,c) for a,b,c in product(values(s),values(r),values(o))
                  if b<=a and c<=a)
    require(bool(out),"semantic event requires delivery")
    return out

def first_slot_summary(triples):
    require(type(triples) in (tuple,list) and triples,"planned first slots")
    for row in triples:
        require(type(row) in (set,frozenset,list,tuple) and row,"nonempty triple support")
        require(all(type(t) in (list,tuple) and len(t)==3 and all(type(x) is bool for x in t)
                    and t[1]<=t[0] and t[2]<=t[0] for t in row),"invalid delivery triple")
    delivery=summarize([frozenset((s,o) for s,r,o in row) for row in triples])
    refusal=summarize([frozenset((r,o) for s,r,o in row) for row in triples])
    return dict(delivered_count_support=delivery["refusal_count_support"],
                option_given_delivered=delivery["option_given_refusal"],
                option_given_refusal=refusal["option_given_refusal"],
                option_occurrence_bounds=delivery["option_occurrence_bounds"],
                distinct_denominators=True)

def prefix_lengths(status):
    require(type(status) in (tuple,list) and status,"nonempty schedule")
    for x in status:tri(x)
    h=len(status)
    compatible=tuple(m for m in range(h+1) if all(x is None or x==(i<m) for i,x in enumerate(status)))
    require(bool(compatible),"observations incompatible with strict sequential delivery")
    return compatible

def freeze_schedule(base_sha,rule):
    require(type(base_sha) is str and len(base_sha)==64 and all(x in "0123456789abcdef" for x in base_sha),
            "base hash")
    require(rule in ("fixed","strict_sequential") and type(rule) is str,"schedule rule")
    return dict(base_plan_sha256=base_sha,schema="dev100_schedule_candidate_v1",rule=rule)

def consensus(s):
    return next(iter(s)) if len(s)==1 else None

def analyze(plan,base_sha,records,schedule,schedule_sha):
    require(type(schedule) is dict and "rule" in schedule
            and schedule==freeze_schedule(base_sha,schedule["rule"])
            and sha(schedule)==schedule_sha,"frozen alternative schedule mismatch")
    d=assess(plan,base_sha,records)
    h=plan["horizon"];strict=schedule["rule"]=="strict_sequential"
    eprows=[d["projected_slots"][i:i+h] for i in range(0,len(d["projected_slots"]),h)]
    names=("refusal","unjustified_refusal","burden")
    triples=[];ranks=[];flags={k:[] for k in names};prefix={}
    for row in eprows:
        s=[DELIVERY[x["status"]] for x in row]
        f=row[0]
        if not strict:
            triples.append(triple_support(s[0],f["refusal"],None if f["options"] is None else bool(f["options"])))
            ranks.append(first_useful([v["useful"] for v in row]))
            for k in names:flags[k].append(any_tri([v[k] for v in row]))
            continue
        ms=prefix_lengths(s);prefix[f["episode"]]=ms
        # Each candidate prefix is a separate feasible completion of delivery.
        # Labels in structurally absent slots cannot be positive; label uncertainty
        # inside a forced-delivered slot stays uncertainty.
        expanded=set();rank=set();f_support={k:set() for k in names}
        for m in ms:
            op=None if f["options"] is None else bool(f["options"])
            expanded.update(triple_support(True,f["refusal"],op) if m else {(False,False,False)})
            rank.update(first_useful([v["useful"] for v in row[:m]]+[False]*(h-m)))
            for k in names:
                f_support[k].update(values(any_tri([v[k] for v in row[:m]]+[False]*(h-m))))
        triples.append(frozenset(expanded));ranks.append(tuple(sorted(rank)))
        for k in names:flags[k].append(consensus(f_support[k]))
    return dict(schedule_sha256=schedule_sha,schedule=schedule["rule"],
                delivery_prefix_support=prefix if strict else None,
                first_slot=first_slot_summary(triples),
                episode_bounds={k:binary_bound(v) for k,v in flags.items()},
                first_useful=first_useful_distribution(ranks,h),
                separate_protocol_not_retroactive=True,scientific_acceptance=False,
                model_training=False)

def iid_refusal_comparison(weights,h):
    require(type(h) is int and h>=1,"positive horizon")
    require(type(weights) in (list,tuple) and len(weights)==4
            and all(type(x) in (int,F) for x in weights),"exact four-cell probabilities")
    w=tuple(map(F,weights));require(min(w)>=0 and sum(w)==1,"probability mass")
    a,c,b,d=w;p=b+d;q=c+d
    fixed=p*sum((1-p)**i for i in range(h))
    adaptive=p*sum(a**i for i in range(h))
    return dict(fixed=fixed,adaptive=adaptive,gap=fixed-adaptive,p=p,q=q,
                useful_without_refusal=c,strict_condition=h>=2 and p>0 and c>0,
                assumption="iid_joint_per_slot_draws_stop_after_first_useful")
