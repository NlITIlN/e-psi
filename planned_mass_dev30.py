"""Prospective binding from planned obligations to evidence, and exact weighted mass support."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

KNOWN=("correct","plus","minus","neutral")
CATEGORIES=KNOWN+("unknown",)

@dataclass(frozen=True)
class Item:
    id:str
    root:str
    semantic_key:str
    weight:F
    critical:bool=False
    def __post_init__(self):
        if any(type(s) is not str or not s.strip() for s in (self.id,self.root,self.semantic_key)):
            raise ValueError("item identity")
        if type(self.weight) is not F or self.weight<=0 or type(self.critical) is not bool:
            raise ValueError("weight or criticality")

@dataclass(frozen=True)
class Observation:
    item_id:str
    root:str
    evidence_id:str
    category:str
    def __post_init__(self):
        if any(type(s) is not str or not s.strip() for s in (self.item_id,self.root,self.evidence_id)):
            raise ValueError("observation identity")
        if self.category not in CATEGORIES:raise ValueError("category")

def resolve(plan,observations):
    plan=tuple(plan)
    if any(type(x) is not Item for x in plan) or len({x.id for x in plan})!=len(plan):
        raise ValueError("unique planned item IDs")
    if len({(x.root,x.semantic_key) for x in plan})!=len(plan):raise ValueError("duplicate same thought/root")
    by={x.id:x for x in plan};events={}
    for o in observations:
        if type(o) is not Observation or o.item_id not in by or by[o.item_id].root!=o.root:
            raise ValueError("unplanned item or mismatched root")
        key=(o.item_id,o.evidence_id)
        if key in events and events[key]!=o:
            raise ValueError("contradictory duplicate evidence identifier")
        events[key]=o
    if not plan:return None
    states={};reasons={};seen_by_item={x.id:set() for x in plan}
    for o in events.values():seen_by_item[o.item_id].add(o.category)
    for x in plan:
        allcats=seen_by_item[x.id]
        cats=allcats-{"unknown"}
        if len(cats)==1:states[x.id]=next(iter(cats));reasons[x.id]="consistent_resolved_observations"
        elif not allcats:states[x.id]="unknown";reasons[x.id]="not_observed"
        elif not cats:states[x.id]="unknown";reasons[x.id]="unresolved_only"
        else:states[x.id]="unknown";reasons[x.id]="conflicting_observations"
    den=sum(x.weight for x in plan)
    masses={c:sum((x.weight for x in plan if states[x.id]==c),start=F(0))/den for c in CATEGORIES}
    critical={c:[x.id for x in plan if x.critical and states[x.id]==c] for c in CATEGORIES}
    return dict(states=states,reasons=reasons,masses=masses,critical=critical,unique_observations=len(events),
        unresolved_observation_present=sorted(k for k,v in seen_by_item.items() if "unknown" in v))

def joint_plus_minus(plan,resolved):
    if resolved is None:return None
    if set(resolved["states"])!={x.id for x in plan}:raise ValueError("roster mismatch")
    den=sum(x.weight for x in plan)
    a=resolved["masses"]["plus"]*den;b=resolved["masses"]["minus"]*den
    points={(a,b)}
    for x in plan:
        if resolved["states"][x.id]=="unknown":
            points={(p+dp,q+dq) for p,q in points for dp,dq in ((x.weight,F(0)),(F(0),x.weight),(F(0),F(0)))}
    return frozenset((p/den,q/den) for p,q in points)

def checks():
    # Direct comparison to all four concrete final labels for every unresolved item.
    rosters=assignments=0
    for n in range(1,4):
        for weights in product((F(1),F(2),F(3)),repeat=n):
            plan=[Item(str(i),"doc","claim"+str(i),w,i==0) for i,w in enumerate(weights)]
            for cats in product(CATEGORIES,repeat=n):
                obs=[Observation(x.id,x.root,"e"+x.id,c) for x,c in zip(plan,cats) if c!="unknown"]
                r=resolve(plan,obs);pts=joint_plus_minus(plan,r)
                u=[i for i,c in enumerate(cats) if c=="unknown"]; brute=set();den=sum(weights)
                for cc in product(KNOWN,repeat=len(u)):
                    final=list(cats)
                    for i,c in zip(u,cc):final[i]=c
                    brute.add((sum(w for w,c in zip(weights,final) if c=="plus")/den,
                               sum(w for w,c in zip(weights,final) if c=="minus")/den))
                    assignments+=1
                assert pts==brute
                assert sum(r["masses"].values())==1
                for c,k in (("plus",0),("minus",1)):
                    assert min(v[k] for v in pts)==r["masses"][c]
                    assert max(v[k] for v in pts)==r["masses"][c]+r["masses"]["unknown"]
                rosters+=1
    plan=[Item("a","doc","a",F(1)),Item("b","doc","b",F(1)),
          Item("c","doc","c",F(3),True),Item("d","doc","d",F(2))]
    rows=[Observation("a","doc","e","plus"),Observation("b","doc","f","minus")]
    r=resolve(plan,rows);p=joint_plus_minus(plan,r)
    return dict(rosters=rosters,assignments=assignments,example_joint_points=len(p),
        example_plus_bounds=["1/7","6/7"],example_minus_bounds=["1/7","6/7"],
        example_both_maximum_feasible=(F(6,7),F(6,7)) in p,
        critical_unknown=r["critical"]["unknown"],no_majority_override=True,scientific_acceptance=False)
