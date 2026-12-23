"""Prospective independent reporting of JSONL transport and qualified row counts.

A packet parse/qualification status is not a semantic outcome or a scientific gate.
Raw observations are retained even when a packet is quarantined.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

@dataclass(frozen=True)
class Packet:
    planned:int
    observed:int
    structural:int
    qualified:int
    errors:int
    final_observed:bool=True
    def __post_init__(self):
        vals=(self.planned,self.observed,self.structural,self.qualified,self.errors)
        if any(type(x) is not int or x<0 for x in vals) or self.planned==0 or type(self.final_observed) is not bool:
            raise ValueError("packet fields")
        if not 0<=self.qualified<=self.structural<=self.observed<=self.planned:
            raise ValueError("monotonic counts")
        if not self.final_observed and any(vals[1:]):
            raise ValueError("no final cannot contain observed counts")
    @property
    def structural_complete(self):
        return self.final_observed and self.errors==0 and self.structural==self.planned
    @property
    def contract_complete(self):
        return self.structural_complete and self.qualified==self.planned

def summarize(packets):
    packets=tuple(packets)
    if not packets or any(type(p) is not Packet for p in packets):raise ValueError("nonempty typed packet roster")
    total=sum(p.planned for p in packets)
    observed=sum(p.observed for p in packets)
    qualified=sum(p.qualified for p in packets)
    gated=sum(p.qualified for p in packets if p.contract_complete)
    return dict(planned_packets=len(packets),final_packets=sum(p.final_observed for p in packets),
        structural_complete=sum(p.structural_complete for p in packets),contract_complete=sum(p.contract_complete for p in packets),
        planned_slots=total,observed_slots=observed,qualified_slots=qualified,packet_gated_slots=gated,
        raw_qualified_fraction=F(qualified,total),packet_gated_fraction=F(gated,total),
        qualified_given_observed=F(qualified,observed) if observed else None,
        scientific_score=None)

def checks():
    # 3 nonempty planned slot sizes, all nested observation counts, protocol errors, absence.
    candidates=[Packet(n,a,b,c,e) for n in range(1,4) for a in range(n+1)
        for b in range(a+1) for c in range(b+1) for e in range(2)]
    candidates += [Packet(n,0,0,0,0,False) for n in range(1,4)]
    pairs=0
    for a,b in product(candidates,repeat=2):
        r=summarize((a,b));assert r['packet_gated_slots']<=r['qualified_slots']<=r['observed_slots']<=r['planned_slots']
        assert r['contract_complete']<=r['structural_complete']<=r['final_packets']
        assert r['scientific_score'] is None
        pairs+=1
    x=summarize((Packet(36,1,1,1,37),Packet(36,36,36,36,0),Packet(36,36,36,36,0)))
    return dict(candidate_packets=len(candidates),paired_rosters=pairs,example={k:str(v) if type(v) is F else v for k,v in x.items()},
        normalized_salvage_in_primary=False,retrospective_reclassification=False)
