"""Post-observation exact audit without changing frozen Dev39 diagnostic."""
from fractions import Fraction as F
import math
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from b_seed_covariance_dev39_receipt import BASE,PATH as PRIOR,replay
PATH=BASE/'evidence/v36_b_seed_covariance_dev39_correlation_audit_2026-12-23.json'
PIN='6c07dd201876b6bc7997c79ec925da182247a70e5fb2700954f4c86d73d8d9be'
def classify(c,i,j):
    a,b=c[i][i],c[j][j];v=c[i][j]
    if a<0 or b<0 or v*v>a*b:raise ValueError('covariance violation')
    if not a or not b:return dict(state='undefined_zero_variance',value=None,squared=None)
    if v*v==a*b:return dict(state='exact_endpoint',value=str(F(1) if v>0 else F(-1)),squared='1')
    return dict(state='interior_or_zero',value=None,squared=str(v*v/(a*b)),sign=(v>0)-(v<0))
def build():
    raw=PRIOR.read_bytes()
    if sha(raw)!=PIN:raise ValueError('raw receipt pin')
    d=replay(strict_json(raw));out={}
    for model,r in d['summary'].items():
        p=r['paired_seed'];c=[[F(v) for v in x] for x in p['raw_probability_sample_covariance']]
        arm=p['arm_order'];exact=[[classify(c,i,j) for j in range(len(arm))] for i in range(len(arm))]
        raw=p['raw_probability_sample_correlation'];roundoff=[]
        for i in range(len(arm)):
            for j in range(len(arm)):
                x=raw[i][j]
                if x is not None and abs(x)>1:
                    if exact[i][j]['state']!='exact_endpoint' or abs(abs(x)-1)>1e-12:raise ValueError('unexpected floating discrepancy')
                    roundoff.append(dict(arm_i=arm[i],arm_j=arm[j],original_float=x,exact=exact[i][j]['value']))
        const=[a for i,a in enumerate(arm) if c[i][i]==0]
        controls=[dict(a=arm[i],b=arm[j],exact=exact[i][j]) for i in range(6,9) for j in range(i+1,9)]
        out[model]=dict(constant_arms=const,control_pairs=controls,raw_corr_roundoff=roundoff,exact_corr_matrix=exact,
            oracle_match_by_arm=dict(Counter(x['arm'] for x in r['ledger'] if x['oracle_match'] is True)))
    return dict(schema='methodology_b_seed_covariance_dev39_post_observation_audit_v1',original_receipt_sha256=PIN,models=out,
        original_unchanged=True,correlation_is_descriptive_fixed_roster_only=True,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    d=build();b=canonical(d);PATH.open('xb').write(b);print(sha(b),{m:{k:r[k] for k in ('constant_arms','control_pairs','raw_corr_roundoff')} for m,r in d['models'].items()})