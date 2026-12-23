"""Prospective certified rational enclosures for §4.2/4.3 logit contrast magnitudes.
Analytic proof in the companion note; no claim that real log is proved by Lean.
Reuse Dev03's exact odds products; never re-score historical float receipts.
"""
from fractions import Fraction as F
from decimal import Decimal,localcontext
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from b_rounding_attainment_dev03 import image
from bc_candidate_reference import rounded
from b_runner_dev01 import canonical,sha
from step3_r05_r06_suite import bayes_posterior,round_to_grid,scan_safe_zone_r05
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'evidence/v36_certified_log_bounds_dev79.json'
N=24
def require(ok,msg):
    if not ok:raise ValueError(msg)
def power2(k):
    return F(2**k) if k>=0 else F(1,2**(-k))
def small_log(x,n):
    # 1<=x<=2; t=(x-1)/(x+1) <= 1/3. Nonnegative series remainder.
    require(type(x) is F and 1<=x<=2 and type(n) is int and n>=1,'small log domain')
    t=(x-1)/(x+1);t2=t*t;term=t;partial=F(0)
    for i in range(n):
        partial+=2*term/(2*i+1);term*=t2
    tail=2*term/((2*n+1)*(1-t2))
    return partial,partial+tail
def ln_bounds(x,n=N):
    require(type(x) is F and x>0 and type(n) is int and n>=1,'positive exact rational and term count')
    k=x.numerator.bit_length()-x.denominator.bit_length()
    y=x/power2(k)
    if y<1:k-=1;y*=2
    require(1<=y<2,'range reduction')
    lo,hi=small_log(y,n);a,b=small_log(F(2),n)
    return (lo+k*a,hi+k*b) if k>=0 else (lo+k*b,hi+k*a)
def scale_interval(iv,c):
    return (iv[0]*c,iv[1]*c) if c>=0 else (iv[1]*c,iv[0]*c)
def abs_interval(iv):
    lo,hi=iv
    if lo>=0:return lo,hi
    if hi<=0:return -hi,-lo
    return F(0),max(-lo,hi)
def compare_le(iv,threshold):
    require(type(threshold) is F and iv[0]<=iv[1],'threshold contract')
    return True if iv[1]<=threshold else False if iv[0]>threshold else None
def compare_gt(iv,threshold):
    q=compare_le(iv,threshold);return None if q is None else not q
def contrast_bounds(values,coefficients,target_terms=(),step=F(1,20),n=N):
    # Dev03 exact odds image already distinguishes the closed hull from attainable endpoints.
    d=image(values,coefficients,target_terms,step=step)
    scale=F(d['scale']);lo=F(d['exp_scaled_lower']);hi=F(d['exp_scaled_upper'])
    target=F(d['exp_scaled_target']);point=F(d['exp_scaled_point'])
    return dict(point=scale_interval(ln_bounds(point/target,n),1/scale),
                low=scale_interval(ln_bounds(lo/target,n),1/scale),
                high=scale_interval(ln_bounds(hi/target,n),1/scale),
                halfwidth=scale_interval(ln_bounds(hi/lo,n),1/(2*scale)),
                closed_contains=d['closure_contains_target'],attainable_contains=d['exact_contains_target'])
def safe(p,lr,step=F(1,20),eps=F(1,4)):
    require(type(p) is F and 0<p<1 and type(lr) is F and lr>0 and type(step) is F and step in (F(1,20),F(1,10)) and type(eps) is F and eps>=0,'SAFE domain')
    post=lambda l:p*l/(1-p+p*l)
    obs={'T+':rounded(post(lr),step),'T-':rounded(post(1/lr),step),'C':rounded(p,step)}
    if any(v in (0,1) for v in obs.values()):return dict(observed=obs,boundary=True,safe=False,metrics=None)
    b=contrast_bounds(obs,{'T+':F(1,2),'T-':F(1,2),'C':F(-1)},step=step)
    g=contrast_bounds(obs,{'T+':F(1,2),'T-':F(-1,2)},[(lr,F(1))],step=step)
    metrics={'abs_bT':abs_interval(b['point']),'abs_gT_err':abs_interval(g['point']),'bT_halfwidth':b['halfwidth'],'gT_halfwidth':g['halfwidth']}
    flags=[compare_le(iv,eps) for iv in metrics.values()]
    verdict=False if False in flags else None if None in flags else True
    return dict(observed=obs,boundary=False,safe=verdict,metrics=metrics)
def serial(iv):return [str(x) for x in iv]
def decimal_check(x,iv):
    # Independent high precision numeric sanity check, not the proof of enclosure.
    with localcontext() as c:
        c.prec=90
        dec=lambda y:Decimal(y.numerator)/Decimal(y.denominator)
        v=dec(x).ln()
        return dec(iv[0])<=v<=dec(iv[1])
def run():
    # Finite numeric sanity comparisons, exact analytic enclosure separately justified.
    nums={F(i,j) for i in range(1,21) for j in range(1,21)}|{F(2)**k for k in (-100,-20,20,100)}
    for x in nums:require(decimal_check(x,ln_bounds(x)),'decimal check '+str(x))
    records=[];mismatches=[];grid_diff=[];unresolved=[];boundary=0
    cases=[(F(p),F(l),step) for p in ('0.2','0.4','0.5','0.6','0.8','0.9') for l in (2,4,6) for step in (F(1,20),)]
    extended=[(F(i,20),F(l),step) for i in range(1,20) for l in ('1/5','1/2','1','2','4','6','20') for step in (F(1,20),F(1,10))]
    for p,lr,step in sorted(set(cases+extended)):
        cert=safe(p,lr,step)
        old=scan_safe_zone_r05([float(p)],[float(lr)],float(step),.25)[0]
        oldgrid={'T+':F(str(round_to_grid(bayes_posterior(float(p),float(lr)),float(step)))),'T-':F(str(round_to_grid(bayes_posterior(float(p),1/float(lr)),float(step)))),'C':F(str(round_to_grid(float(p),float(step))))}
        same=oldgrid==cert['observed']
        ident=[str(p),str(lr),str(step)]
        if not same:grid_diff.append(dict(case=ident,legacy={k:str(v) for k,v in oldgrid.items()},exact={k:str(v) for k,v in cert['observed'].items()}))
        elif cert['safe'] is None:unresolved.append(ident)
        elif old['safe']!=cert['safe']:mismatches.append(dict(case=ident,legacy=old['safe'],certified=cert['safe']))
        boundary+=int(cert['boundary'])
        records.append(dict(case=ident,default=tuple((p,lr,step)) in cases,observed={k:str(v) for k,v in cert['observed'].items()},boundary=cert['boundary'],certified_safe=cert['safe'],legacy_safe=bool(old['safe']),same_grid=same,metrics={k:serial(v) for k,v in cert['metrics'].items()} if cert['metrics'] else None))
    # T19 historical and corrected vectors, exact independent interval values and sign.
    t19={}
    for name,q in [('historical',F(3,10)),('corrected',F(1,4))]:
        ct=contrast_bounds({'T+':F(17,20),'T-':q,'C':F(3,5)},{'T+':F(1,2),'T-':F(1,2),'C':F(-1)})
        require(ct['closed_contains'] and compare_gt(abs_interval(ct['point']),F(3,100)) is True,'T19 certificate')
        t19[name]={k:serial(v) if isinstance(v,tuple) else v for k,v in ct.items()}
    return dict(schema='v36_dev79_certified_log_bounds_v1',term_count=N,decimal_sanity_cases=len(nums),safe_cases=len(records),default_cases=len(cases),boundary_cases=boundary,grid_differences=grid_diff,matched_grid_decision_differences=mismatches,unresolved_thresholds=unresolved,records=records,t19=t19,scientific_acceptance=False,model_training=False,scope='rational analytic enclosures and finite independent Decimal checks; exact odds/attainment inherited Dev03; no formal real-log theorem, no historical rescoring, no model inference')
if __name__=='__main__':
    d=run();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),{k:d[k] for k in ('safe_cases','default_cases','boundary_cases','decimal_sanity_cases','grid_differences','matched_grid_decision_differences','unresolved_thresholds')})
