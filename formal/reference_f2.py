"""F2 exact-probability differential audit, not a model score or proof of float semantics."""
from fractions import Fraction as F
from math import isclose
from pathlib import Path
import sys
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bc_candidate_reference import rounded
from step3_r05_r06_suite import bayes_posterior,round_to_grid,evaluate_block_r05


def exact_probability_round(p: F, step: F) -> F:
    """Use only exact inputs, not binary floats mistaken for exact provenance."""
    if type(p) is not F or type(step) is not F:
        raise TypeError('exact Fraction probability and step required')
    return rounded(p,step)


def brute_grid(p,step):
    return min((k*step for k in range(int(1/step)+1)),
               key=lambda v:(abs(v-p),int(v/step)%2))


def run():
    comparisons=undefined=0
    for denom in range(1,21):
        for i in range(denom+1):
            p=F(i,denom)
            for lr in (F(0),F(1,20),F(1,4),F(1,2),F(1),F(2),F(4),F(20)):
                d=p*lr+1-p
                if not d:
                    try: bayes_posterior(float(p),float(lr))
                    except ValueError: undefined+=1
                    else: raise AssertionError('undefined accepted')
                else:
                    q=p*lr/d
                    assert isclose(bayes_posterior(float(p),float(lr)),float(q),abs_tol=1e-12,rel_tol=1e-12)
                comparisons+=1
    bad=[]; checks=0; ties=0
    for den in (10,20,40,100):
        step=F(1,den)
        for i in range(den):
            p=(F(i)+F(1,2))*step
            expected=brute_grid(p,step)
            assert exact_probability_round(p,step)==expected
            fl=round_to_grid(float(p),float(step))
            if F(str(fl))!=expected:
                bad.append(dict(p=str(p),step=str(step),expected=str(expected),legacy_float=fl))
            ties+=1
            for epsilon in (F(-1,1000000000),F(0),F(1,1000000000)):
                q=p+epsilon
                assert exact_probability_round(q,step)==brute_grid(q,step)
                checks+=1
    try: exact_probability_round(0.075,F(1,20))
    except TypeError: pass
    else: raise AssertionError('accidental floating input')
    assert exact_probability_round(F(3,11),F(1,20))==F(1,4)
    assert exact_probability_round(F(6,7),F(1,20))==F(17,20)
    t19={}
    for tag,m in [('corrected',0.25),('legacy_fixture',0.30)]:
        x=evaluate_block_r05(p0=.6,arm_probs={'T+':.85,'T-':m,'F+':.60,'F-':.60},control_probs=[.60],lr_map={'T+':4.,'T-':.25},step=.05)['contrasts']['b_T']
        assert x['within_rounding_band'] is True
        t19[tag]={k:x[k] for k in ('point','band_low','band_high','within_rounding_band')}
    safe_zone_differences=[]
    for p in map(F,("0.2","0.4","0.5","0.6","0.8","0.9")):
        for lr in map(F,(2,4,6)):
            exact=tuple(exact_probability_round(q,F(1,20)) for q in (p,p*lr/(p*lr+1-p),p/lr/(p/lr+1-p)))
            old=tuple(F(str(round_to_grid(v,.05))) for v in (float(p),bayes_posterior(float(p),float(lr)),bayes_posterior(float(p),1/float(lr))))
            if exact!=old: safe_zone_differences.append((str(p),str(lr),list(map(str,exact)),list(map(str,old))))
    assert not safe_zone_differences
    assert len(bad)==19 and ties==170 and checks==510
    return dict(bayes_comparisons=comparisons,undefined_cases=undefined,exact_grid_checks=checks,midpoints=ties,
                legacy_float_midpoint_mismatches=bad,t19=t19,
                default_safe_zone_pairs=18,default_safe_zone_grid_values=54,default_safe_zone_differences=safe_zone_differences,
                scope='finite reference audit; exact inputs only; historical float runner and receipts unchanged')

if __name__=='__main__': print(json.dumps(run(),indent=2))
