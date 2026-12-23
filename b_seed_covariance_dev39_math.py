"""Prospective paired-seed diagnostics. Complete blocks only; no imputed covariance."""
from fractions import Fraction as F
from collections import Counter
import math
from b_runner_dev01 import B_ARMS,MODELS,decode
from b_seed_covariance_dev39_plan import SEEDS
from b_structured_oracle_dev04 import STEP

def covariance(x):
    n=len(x)
    if n<2:return None
    d=len(x[0])
    if not d or any(len(row)!=d for row in x):raise ValueError('matrix dimensions')
    shifted=[[v-x[0][i] for i,v in enumerate(row)] for row in x]
    means=[sum(row[i] for row in shifted)/n for i in range(d)]
    return [[sum((row[i]-means[i])*(row[j]-means[j]) for row in shifted)/(n-1)
             for j in range(d)] for i in range(d)]
def rank_exact(a):
    rows=[list(map(F,row)) for row in a];r=0
    if not rows:return 0
    for j in range(len(rows[0])):
        k=next((k for k in range(r,len(rows)) if rows[k][j]),None)
        if k is None:continue
        rows[r],rows[k]=rows[k],rows[r];d=rows[r][j];rows[r]=[v/d for v in rows[r]]
        for k in range(r+1,len(rows)):
            v=rows[k][j];rows[k]=[u-v*w for u,w in zip(rows[k],rows[r])]
        r+=1
        if r==len(rows):break
    return r
def describe(rows):
    if set(rows)-{(s,a) for s in SEEDS for a in B_ARMS}:raise ValueError('unexpected key')
    complete=[];strict=[];ledger=[];counts=Counter(planned=len(SEEDS)*len(B_ARMS))
    for seed in SEEDS:
        vals={};good={}
        for arm in B_ARMS:
            o=rows.get((seed,arm))
            v=decode(o['text']) if o and o['status']=='ok' else None
            reason=('not_observed' if o is None else o['status']) if not o or o['status']!='ok' else 'invalid_format' if v is None else 'off_grid' if v%STEP else 'boundary' if v in (0,1) else 'strict_interior'
            if v is not None:vals[arm]=v
            if reason=='strict_interior':good[arm]=v
            counts[reason]+=1
            ledger.append(dict(seed=seed,arm=arm,reason=reason,value=str(v) if v is not None else None))
        if len(vals)==len(B_ARMS):complete.append((seed,[vals[a] for a in B_ARMS]))
        if len(good)==len(B_ARMS):strict.append((seed,[math.log(float(good[a]/(1-good[a]))) for a in B_ARMS]))
    raw=covariance([r for _,r in complete]);logs=covariance([r for _,r in strict])
    def corr(m):
        return None if m is None else [[m[i][j]/math.sqrt(m[i][i]*m[j][j]) if m[i][i]>0 and m[j][j]>0 else None for j in range(len(m))] for i in range(len(m))]
    raw_rank=rank_exact(raw) if raw is not None else None
    if raw_rank is not None and raw_rank>len(complete)-1:raise ArithmeticError('covariance rank')
    return dict(counts=dict(counts),ledger=ledger,arm_order=list(B_ARMS),
        raw_complete_seeds=[s for s,_ in complete],strict_logit_complete_seeds=[s for s,_ in strict],
        raw_probability_sample_covariance=[[str(v) for v in row] for row in raw] if raw is not None else None,
        raw_probability_sample_correlation=corr(raw),raw_covariance_rank=raw_rank,
        strict_logit_sample_covariance=logs,strict_logit_sample_correlation=corr(logs),
        strict_logit_covariance_rank_upper_bound=len(strict)-1 if len(strict)>=2 else None,
        population_covariance_estimated=False,missing_imputed=False,scientific_acceptance=False)