"""F3 finite reference correspondence, not scientific acceptance or extracted program proof."""
from fractions import Fraction as F
from itertools import product,combinations_with_replacement
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from a_pilot_reference import audit,CLASSES,REFUSAL,UNKNOWN
from bc_candidate_reference import did_bounds
from c_joint_completion_dev12 import pair,inverse
from reference_f2_interval import rounded_interval

def run():
    plan=[(str(i),'one-synthetic-family',t) for i,t in enumerate(CLASSES)]
    a_checks=0
    for predictions in product(CLASSES,repeat=4):
        strict=sum(t==p for t,p in zip(CLASSES,predictions))/4
        binary=sum((t=='A00')==(p=='A00') for t,p in zip(CLASSES,predictions))/4
        assert strict<=binary
        out=audit(plan,list(zip(map(str,range(4)),predictions)))
        assert out['ba4_point_conservative']==F(strict)
        assert out['coverage']==1
        a_checks+=1
    # Binary correctness 4/4 does not certify four-class diagnosis.
    swapped=('A00','A01','A10','A11')
    assert audit(plan,list(zip(map(str,range(4)),swapped)))['ba4_point_conservative']==F(1,2)
    # Missing and explicit refusal are not valid four-way class predictions.
    missing=audit(plan,[('1','A10'),('2','A01'),('3','A11')])
    refused=audit(plan,[('0',REFUSAL),('1','A10'),('2','A01'),('3','A11')])
    assert missing['matrix']['A00'][UNKNOWN]==1 and missing['fpr_possible_counts']==(0,1)
    assert refused['matrix']['A00'][REFUSAL]==1 and refused['fpr_possible_counts']==(0,0)
    assert missing['coverage']==refused['coverage']==F(3,4)
    assert missing['ba4_point_conservative']==refused['ba4_point_conservative']==F(3,4)
    # Every corner of exact, independently admissible cell intervals.
    cells=((0,0),(0,1),(1,0),(1,1))
    vals=(F(0),F(1,2),F(1))
    intervals=list(combinations_with_replacement(vals,2))
    bounds_checks=corner_checks=0
    for combo in product(intervals,repeat=4):
        b=did_bounds(dict(zip(cells,combo)))
        ds=[]
        for x00,x01,x10,x11 in product(*combo):
            d=(x11-x01)-(x10-x00)
            ds.append(d)
            assert b[0]<=d<=b[1]
            assert ((x11-x01)>(x10-x00))==(d>0)
            assert (x10-x00)-(x11-x01)==-d
            corner_checks+=1
        assert b==(min(ds),max(ds))
        bounds_checks+=1
    signed=[F(i,12) for i in range(-12,13)]
    for a0,a1 in product(signed,repeat=2):
        m,d=pair(a0,a1)
        assert (m,d)==((a0+a1)/2,a1-a0)
        assert inverse(m,d)==(a0,a1)
    pairs={pair(F(0),F(i)) for i in (0,1)}
    assert (F(0),F(1)) not in pairs and pairs=={(F(0),F(0)),(F(1,2),F(1))}
    # Independent peer review: wide interval includes more than neighboring cells;
    # decimal provenance can disappear, and tiny float epsilon can be lost.
    assert rounded_interval(F(0),F(3,40),F(1,20))==(F(0),F(1,20),F(1,10))
    assert 0.5+2**-60==0.5
    assert float(F(3,40)-F(1,10**18))==float(F(3,40)+F(1,10**18))
    assert str(3*0.025)=='0.07500000000000001'
    assert str(0.9+0.05)=='0.9500000000000001'
    assert str(3*0.1)=='0.30000000000000004'
    assert F(3,2)-F(0.075)/F(0.05)==F(1,7205759403792794)
    assert F(19,2)-F(0.95)/F(0.1)==F(7,7205759403792794)
    return dict(a_valid_prediction_vectors=a_checks,a_missing_refusal_cases=2,
                a_rank_counterexample={'four_class':"1/2",'binary':"1"},
                c_interval_rosters=bounds_checks,c_corners=corner_checks,c_coordinate_points=len(signed)**2,
                c_impossible_cartesian_pair=["0","1"],peer_numeric_checks=8,
                scope="finite exact correspondence; no empirical model performance or causal inference")
if __name__=='__main__':print(json.dumps(run(),indent=2))
