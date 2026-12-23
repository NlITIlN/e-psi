"""Prospective distinction: no response, partial response, and final packet status."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

STATES=('unobserved','partial','final')
@dataclass(frozen=True)
class PacketState:
    planned:int
    observed:int
    structural:int
    qualified:int
    errors:int
    state:str
    def __post_init__(self):
        vals=(self.planned,self.observed,self.structural,self.qualified,self.errors)
        if any(type(x) is not int or x<0 for x in vals) or self.planned==0 or self.state not in STATES:raise ValueError("packet fields")
        if not 0<=self.qualified<=self.structural<=self.observed<=self.planned:raise ValueError("nested counts")
        if self.state=='unobserved' and any(vals[1:]):raise ValueError("unobserved cannot carry parsed evidence")
    @property
    def structurally_complete(self):
        return self.state=='final' and self.errors==0 and self.structural==self.planned
    @property
    def contract_complete(self):
        return self.structurally_complete and self.qualified==self.planned

def summary(packets):
    p=tuple(packets)
    if not p or any(type(x) is not PacketState for x in p):raise ValueError("packet roster")
    n=sum(x.planned for x in p);observed=sum(x.observed for x in p);qualified=sum(x.qualified for x in p)
    return dict(planned_packets=len(p),response_observed_packets=sum(x.state!='unobserved' for x in p),
        partial_packets=sum(x.state=='partial' for x in p),final_packets=sum(x.state=='final' for x in p),
        structurally_complete=sum(x.structurally_complete for x in p),contract_complete=sum(x.contract_complete for x in p),
        planned_slots=n,recognized_slots=observed,qualified_slot_diagnostic=qualified,
        qualified_slots_final_only=sum(x.qualified for x in p if x.state=='final'),
        qualified_slots_partial_only=sum(x.qualified for x in p if x.state=='partial'),
        packet_gated_slots=sum(x.qualified for x in p if x.contract_complete),
        conditional_qualification=F(qualified,observed) if observed else None,scientific_score=None)

def checks():
    opts=[PacketState(n,a,b,c,e,s) for n in range(1,4) for a in range(n+1)
        for b in range(a+1) for c in range(b+1) for e in range(2) for s in ('partial','final')]
    opts += [PacketState(n,0,0,0,0,'unobserved') for n in range(1,4)]
    pairs=0
    for a,b in product(opts,repeat=2):
        r=summary((a,b))
        assert r['packet_gated_slots']<=r['qualified_slots_final_only']<=r['qualified_slot_diagnostic']<=r['recognized_slots']<=r['planned_slots']
        assert r['qualified_slot_diagnostic']==r['qualified_slots_final_only']+r['qualified_slots_partial_only']
        assert r['response_observed_packets']==r['partial_packets']+r['final_packets']
        assert r['contract_complete']<=r['structurally_complete']<=r['final_packets']
        pairs+=1
    example=summary((PacketState(36,36,36,36,0,'final'),PacketState(36,10,10,10,0,'partial'),PacketState(36,0,0,0,0,'unobserved')))
    # Even all rows emitted before a service failure do not make a confirmed final packet.
    all_partial=summary((PacketState(36,36,36,36,0,'partial'),))
    assert all_partial['qualified_slot_diagnostic']==36 and all_partial['contract_complete']==0
    return dict(candidate_packets=len(opts),paired_rosters=pairs,example={k:str(v) if type(v) is F else v for k,v in example.items()},
        complete_rows_partial_not_complete_packet=True,retrospective_reclassification=False,scientific_acceptance=False)
