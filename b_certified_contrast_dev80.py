"""Versioned prospective exact contrast adapter; never replace frozen historical values."""
from fractions import Fraction as F
from collections import defaultdict, Counter
from math import lcm,isfinite
import re,sys,platform
from b_runner_dev01 import BASE,CONTROL,B_ARMS,STEP,prior,oracle_for,canonical,sha,strict_json
from runner_dev02_supplement import load,digest,B_FILE,block_metrics
from b_rounding_attainment_dev03 import image,odds
from formal.reference_f7_log_bounds import ln_bounds,scale_interval,abs_interval,compare_gt,compare_le,safe as reference_safe
from bc_candidate_reference import rounded
from step3_r05_r06_suite import bayes_posterior,round_to_grid,scan_safe_zone_r05
OUT=BASE/'evidence/v36_certified_contrast_dev80.json'
D03=BASE/'evidence/v36_b_exact_attainment_dev03_2026-12-23.json'
D03_PIN='7e41059204517373ad50ef0ea6f489647c8f7dd2e06a84411ab7e796447ee07e'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def exact(x):
    # Caller must explicitly supply exact rational provenance (strings or Fraction or integer).
    if type(x) is F:q=x
    elif type(x) is int:q=F(x)
    elif type(x) is str and len(x)<=128 and re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*|\.[0-9]+)?',x):q=F(x)
    else:raise ValueError('exact rational provenance required, not float/bool')
    require(max(abs(q.numerator).bit_length(),q.denominator.bit_length())<=128,'exact rational resource limit')
    return q
def serial(iv):return [str(x) for x in iv]
def numeric_bounds(d):
    scale=F(d['scale']);lo=F(d['exp_scaled_lower']);hi=F(d['exp_scaled_upper'])
    target=F(d['exp_scaled_target']);point=F(d['exp_scaled_point'])
    return dict(point=scale_interval(ln_bounds(point/target),1/scale),
                low=scale_interval(ln_bounds(lo/target),1/scale),
                high=scale_interval(ln_bounds(hi/target),1/scale),
                halfwidth=scale_interval(ln_bounds(hi/lo),1/(2*scale)))
def evaluate(observations,coefficients,target_terms,step=STEP,point_threshold=None,halfwidth_threshold=None):
    """None target_terms means target not identified; [] explicit zero log target."""
    require(type(observations) is dict and type(coefficients) is dict,'mapping required')
    step=exact(step);require(step in (F(1,20),F(1,10)),'declared grid step')
    require(len(coefficients)<=32,'coefficient roster size')
    w={k:exact(v) for k,v in coefficients.items() if exact(v)!=0}
    require(all(type(k) is str and k for k in w),'coefficient key')
    pt=None if point_threshold is None else exact(point_threshold);hw=None if halfwidth_threshold is None else exact(halfwidth_threshold)
    require(all(t is None or t>=0 for t in (pt,hw)),'threshold domain')
    blockers={};vals={}
    for k in w:
        if k not in observations:blockers[k]='not_observed';continue
        row=observations[k]
        require(type(row) is dict and set(row)=={'kind','value'},'typed observation required')
        kind=row['kind']
        require(kind in ('observed_grid','not_observed','invalid','unidentified'),'observation kind')
        if kind!='observed_grid':
            require(row['value'] is None,'unresolved observation must not carry a numeric value')
            blockers[k]=kind;continue
        p=exact(row['value']);require(0<=p<=1,'probability domain')
        if p in (0,1):blockers[k]='boundary';continue
        if p%step:blockers[k]='off_grid';continue
        vals[k]=p
    target_unidentified=target_terms is None
    t=[]
    if not target_unidentified:
        require(type(target_terms) in (list,tuple) and len(target_terms)<=32,'target roster')
        for base,c in target_terms:
            c=exact(c)
            if c==0:continue
            base=exact(base);require(base>0,'positive target log base')
            t.append((base,c))
    # Cap arithmetic scale/exponents before exact powers; do not silently approximate.
    weights=list(w.values())+[c for _,c in t]
    s=lcm(*(c.denominator for c in weights))
    require(s<=1024 and all(abs(c*s)<=1024 for c in weights) and sum(abs(c*s) for c in weights)<=4096,'exact power resource limit')
    status=dict(blockers=blockers,target_unidentified=target_unidentified,closed_contains=None,attainable_contains=None,
                closure_only=None,point_abs_gt_threshold=None,halfwidth_le_threshold=None,bounds=None,exact_odds_image=None,
                scientific_acceptance=False,model_training=False)
    if blockers or target_unidentified:return dict(status,status='unresolved')
    d=image(vals,w,t,step);b=numeric_bounds(d)
    return dict(status,status='calculable',closed_contains=d['closure_contains_target'],attainable_contains=d['exact_contains_target'],
         closure_only=d['closure_only'],point_abs_gt_threshold=None if pt is None else compare_gt(abs_interval(b['point']),pt),
         halfwidth_le_threshold=None if hw is None else compare_le(b['halfwidth'],hw),bounds={k:serial(v) for k,v in b.items()},exact_odds_image=d)
def historical_replay():
    raw=D03.read_bytes();require(sha(raw)==D03_PIN,'Dev03 exact archive pin')
    old_exact=strict_json(raw)
    groups=defaultdict(dict)
    for r in load(B_FILE)['score']['ledger']:
        k=(r['model'],r['block']);require(r['arm'] not in groups[k],'duplicate arm');groups[k][r['arm']]=r
    lookup={(d['model'],d['block']):d['contrasts'] for d in old_exact['blocks']}
    require(len(groups)==len(lookup)==14,'block census')
    result=[];cnt=Counter();max_distance=F(0);name_max=None
    for (model,b),rs in sorted(groups.items()):
        old=block_metrics(b,rs);p=prior(b);p_odds=odds(p)
        obs={k:dict(kind='observed_grid',value=r['value']) if r['valid'] else dict(kind='not_observed' if r['value'] is None else 'invalid',value=None) for k,r in rs.items()}
        pos=dict.fromkeys(CONTROL,F(1,3));neg=dict.fromkeys(CONTROL,F(-1,3))
        lr={a:F(oracle_for(b,a)[2]) for a in B_ARMS[:6]}
        specs={'dC':(pos,[(p_odds,1)],old['dC'])}
        for a in B_ARMS[:6]:
            specs['r0:'+a]=({a:1},[(p_odds,1),(lr[a],1)],old['r0'].get(a))
            specs['rC:'+a]=({a:1,**neg},[(lr[a],1)],old['rC'].get(a))
        for lab in ('T','F','W'):
            a,z=lab+'+',lab+'-';common=[(lr[a],F(1,2)),(lr[z],F(1,2))]
            specs['g:'+lab]=({a:F(1,2),z:F(-1,2)},[(lr[a],F(1,2)),(lr[z],F(-1,2))],old['pairs'][lab]['g_residual'])
            specs['b0:'+lab]=({a:F(1,2),z:F(1,2)},[(p_odds,1),*common],old['pairs'][lab]['b_prior_residual'])
            specs['bC:'+lab]=({a:F(1,2),z:F(1,2),**neg},common,old['pairs'][lab]['b_control_residual'])
        known=lookup[(model,b)]
        for name,(co,t,legacy) in specs.items():
            r=evaluate(obs,co,t)
            cnt['planned']+=1
            if r['status']=='unresolved':
                require(name not in known and legacy is None,'unresolved prior mismatch')
                cnt['unresolved']+=1;result.append(dict(model=model,block=b,contrast=name,status=r['status'],blockers=r['blockers']))
                continue
            require(name in known and legacy is not None,'calculable prior mismatch')
            expected=known[name];d=r['exact_odds_image']
            require(all(expected[k]==v for k,v in d.items()),'exact odds image mismatch')
            cnt['calculable']+=1;cnt['closure_contains']+=r['closed_contains'];cnt['exact_contains']+=r['attainable_contains'];cnt['closure_only']+=r['closure_only']
            mismatch=legacy['within_rounding_band']!=r['closed_contains']
            require(mismatch==expected['legacy_float_differs_from_exact_closure'],'legacy closure mismatch')
            cnt['float_closure_mismatch']+=mismatch
            legacy_vals={'point':legacy['point'],'low':legacy['band_low'],'high':legacy['band_high'],'halfwidth':(legacy['band_high']-legacy['band_low'])/2}
            for k,value in legacy_vals.items():
                require(isfinite(value),'finite legacy coordinate')
                # Explicit binary float comparison only, not conversion to exact observed provenance.
                numeric=F.from_float(value);a,z=map(F,r['bounds'][k]);distance=max(a-numeric,numeric-z,F(0))
                require(distance<=F(1,10**12),'legacy coordinate exceeds declared comparison tolerance')
                if distance>max_distance:max_distance=distance;name_max=[model,b,name,k]
                cnt['numeric_coordinate_comparisons']+=1
            result.append(dict(model=model,block=b,contrast=name,status='calculable',closed_contains=r['closed_contains'],attainable_contains=r['attainable_contains'],closure_only=r['closure_only'],legacy_float_closure_mismatch=mismatch))
    return dict(counts=dict(cnt),max_legacy_distance_from_certified_interval=str(max_distance),max_distance_locator=name_max,tolerance='1/1000000000000',rows=result,source_receipt_sha256=digest(B_FILE),dev03_receipt_sha256=D03_PIN)
def midpoint_stress():
    p,lr,step=F(1,3),F(33,14),F(1,20);eps=F(1,4)
    plus=p*lr/(1-p+p*lr);minus=p/lr/(1-p+p/lr)
    require((plus,minus)==(F(33,61),F(7,40)),'exact posterior witness')
    r=reference_safe(p,lr,step,eps);require(r['safe'] is True,'exact SAFE')
    neg=bayes_posterior(float(p),1/float(lr));legacy=scan_safe_zone_r05([float(p)],[float(lr)],float(step),float(eps))[0]
    legacy_grid={'T+':F(str(round_to_grid(bayes_posterior(float(p),float(lr)),float(step)))),'T-':F(str(round_to_grid(neg,float(step)))),'C':F(str(round_to_grid(float(p),float(step))))}
    wrong={**r['observed'],'T-':F(3,20)}
    bco={'T+':F(1,2),'T-':F(1,2),'C':F(-1)};gco={'T+':F(1,2),'T-':F(-1,2)}
    obs={k:dict(kind='observed_grid',value=str(v)) for k,v in wrong.items()}
    w=evaluate(obs,bco,[],step,point_threshold=eps,halfwidth_threshold=eps)
    g=evaluate(obs,gco,[(lr,1)],step,point_threshold=eps,halfwidth_threshold=eps)
    require(w['halfwidth_le_threshold'] is False,'wrong neighbor SAFE failure')
    return dict(p=str(p),lr=str(lr),step=str(step),epsilon=str(eps),exact_posterior=[str(plus),str(minus)],exact_grid={k:str(v) for k,v in r['observed'].items()},certified_safe=True,certified_metrics={k:serial(v) for k,v in r['metrics'].items()},wrong_neighbor_grid={k:str(v) for k,v in wrong.items()},wrong_neighbor_bT_bounds=w['bounds'],wrong_neighbor_gT_bounds=g['bounds'],
                actual_legacy_grid={k:str(v) for k,v in legacy_grid.items()},legacy_safe=bool(legacy['safe']),legacy_bT_halfwidth=legacy['b_T_halfwidth'],legacy_negative_repr=repr(neg),legacy_negative_hex=neg.hex(),legacy_division_repr=repr(neg/float(step)),runtime=sys.version,platform=platform.platform(),legacy_flip_confirmed=(legacy_grid==wrong and legacy['safe'] is False),scope='one targeted case outside Dev79 266-case grid, no prevalence estimate')
def run():
    return dict(schema='v36_dev80_certified_contrast_v1',historical=historical_replay(),midpoint=midpoint_stress(),scientific_acceptance=False,model_training=False,scope='prospective exact adapter and read-only differential replay, historical decisions unchanged; no model dispatch')
if __name__=='__main__':
    d=run();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),d['historical']['counts'],d['historical']['max_legacy_distance_from_certified_interval'],d['midpoint']['legacy_flip_confirmed'])
