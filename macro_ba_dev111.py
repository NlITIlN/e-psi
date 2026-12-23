"""Prospective multiclass balanced accuracy (macro average of class recalls).
Conservative simultaneous one-sided lower confidence bounds, exact rational
brackets on CP endpoints. Requires independently valid marginal class models.
No claim of scientific admission or change to the RC1 metric.
"""
from fractions import Fraction as F
from r13_exact_reference import cp_accepts,binomial_tail
from finite_frame_fpr_dev106 import require,rational
def cp_lower_bracket(n,x,alpha,grid=10000):
    alpha=rational(alpha)
    require(type(n) is int and n>0 and type(x) is int and 0<=x<=n,'positive known class denominator')
    require(0<alpha<1 and type(grid) is int and 1<=grid<=1000000,'tail and grid limit')
    if x==0:return F(0),F(0)
    lo,hi=0,grid
    # Lower CP endpoint is unique root P_p(X>=x)=alpha for x>0.
    while hi-lo>1:
        mid=(lo+hi)//2
        if cp_accepts(n,x,F(mid,grid),bound='lower',tail=alpha):lo=mid
        else:hi=mid
    low=F(lo,grid)
    if binomial_tail(n,x,low,upper=True)==alpha:return low,low
    return low,F(hi,grid)
def validate(rows,alpha,grid):
    require(type(rows) in (tuple,list) and len(rows)>=2,'prespecified class roster')
    require(0<rational(alpha)<1 and type(grid) is int and 1<=grid<=1000000,'tail/grid')
    seen=set()
    for r in rows:
        require(type(r) is dict and set(r)=={'class_id','n','correct','unknown','alpha'},'class fields')
        i,n,x,u=r['class_id'],r['n'],r['correct'],r['unknown']
        require(type(i) is str and i.strip()==i and i and i not in seen,'unique class ID')
        seen.add(i)
        require(all(type(v) is int for v in (n,x,u)) and n>0 and x>=0 and 0<=u<=n-x,'known class denominator / verdicts')
        require(0<rational(r['alpha'])<1,'allocated class tail')
    require(sum(rational(r['alpha']) for r in rows)<=rational(alpha),'simultaneous alpha budget')
def evaluate(rows,target=F(4,5),alpha=F(1,20),grid=10000):
    validate(rows,alpha,grid);target=rational(target)
    require(0<=target<=1,'BA target')
    k=len(rows);per=[]
    for r in rows:
        lo=cp_lower_bracket(r['n'],r['correct'],r['alpha'],grid)
        hi=cp_lower_bracket(r['n'],r['correct']+r['unknown'],r['alpha'],grid)
        per.append(dict(class_id=r['class_id'],n=r['n'],correct=r['correct'],unknown=r['unknown'],alpha=str(rational(r['alpha'])),worst=lo,favorable=hi))
    worst=tuple(sum((r['worst'][i] for r in per),F(0))/k for i in (0,1))
    favorable=tuple(sum((r['favorable'][i] for r in per),F(0))/k for i in (0,1))
    # Lower grid point never exceeds exact simultaneous lower bound. If
    # favorable upper < target, no completion meets this selected bound.
    # Otherwise uncertain (possibly numerical grid only).
    if worst[0]>=target:status='conditional_robust_pass'
    elif favorable[1]<target:status='selected_bound_not_met'
    elif worst[1]<target and favorable[0]>=target:status='unresolved_verdicts'
    else:status='unresolved_bound_or_verdicts'
    xs=sum(r['correct'] for r in rows); us=sum(r['unknown'] for r in rows);ns=sum(r['n'] for r in rows)
    macro=(sum((F(r['correct'],r['n']) for r in rows),F(0))/k,sum((F(r['correct']+r['unknown'],r['n']) for r in rows),F(0))/k)
    return dict(status=status,per_class=per,worst_ba_lower_bracket=worst,favorable_ba_lower_bracket=favorable,
        descriptive_macro_BA_range=macro,descriptive_micro_accuracy_range=(F(xs,ns),F(xs+us,ns)),
        all_classes_worst_lower_ge_target=all(r['worst'][0]>=target for r in per),
        simultaneous_confidence_at_least=str(1-rational(alpha)),scientific_acceptance=False,scientific_admission=False,
        nominal_population_model_verified=False,model_training=False,holdout_access=False,calibration_access=False)
def rows_from(counts):
    return [dict(class_id=f'c{i}',n=n,correct=x,unknown=u,alpha=str(F(1,20*len(counts)))) for i,(n,x,u) in enumerate(counts)]
def enc(v):
    if type(v) is F:return str(v)
    if type(v) is dict:return {k:enc(x) for k,x in v.items()}
    if type(v) in (list,tuple):return [enc(x) for x in v]
    return v
def report():
    cases={
      'imbalanced_micro_not_macro':[(90,90,0),(3,0,0),(3,0,0),(4,0,0)],
      'one_class_below_floor_macro_can_pass':[(40,40,0),(40,40,0),(40,40,0),(40,30,0)],
      'classwise_all_correct':[(20,20,0)]*4,
      'unknown_completion':[(40,40,0),(40,40,0),(40,40,0),(40,23,7)]}
    return enc(dict(schema='v36_dev111_macro_ba_reference_v1',scope='synthetic known-class roster only; equal macro class weights; Bonferroni allocation frozen; not binary triage or a new approved criterion',
        grid=10000,target='4/5',alpha='1/20',cases={k:evaluate(rows_from(v)) for k,v in cases.items()},
        scientific_admission=False,scientific_acceptance=False,model_training=False,holdout_access=False,calibration_access=False))
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
