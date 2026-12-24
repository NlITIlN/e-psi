"""Independent exact breakpoint constructor and certificate for the Dev183 theorem."""
from fractions import Fraction as F
from itertools import product
from macro_ba_all_correct_dev181 import max_all_correct
from finite_frame_fpr_dev106 import require,rational
def breakpoint_reference(counts,target):
    """Enumerate possible number of largest capped coordinates, not iterative removal."""
    require(type(counts) in (tuple,list) and len(counts)>=2 and all(type(n) is int and n>0 for n in counts),'positive class denominators')
    t=rational(target);require(0<t<1,'interior target')
    k=len(counts);ordered=sorted(counts,reverse=True);b=k*t
    solutions=set()
    for m in range(k):
        if b<=m:continue
        l=(b-m)/sum(ordered[m:])
        if m and ordered[m-1]*l<1:continue
        if ordered[m]*l>1:continue
        p=tuple(min(F(1),n*l) for n in counts)
        if sum(p)==b:solutions.add((l,p))
    require(len(solutions)==1,'unique breakpoint solution')
    return next(iter(solutions))
def certificate(counts,target):
    p,v=max_all_correct(counts,target)
    l,q=breakpoint_reference(counts,target)
    require(p==q,'constructor mismatch')
    require(l>0 and all(0<x<=1 for x in q),'candidate domain')
    require(sum(q)==len(q)*rational(target),'budget equality')
    require(all(x==n*l or (x==1 and 1<=n*l) for n,x in zip(counts,q,strict=True)),'formal complementarity')
    calc=F(1)
    for n,x in zip(counts,q,strict=True):calc*=x**n
    require(calc==v,'value mismatch')
    return dict(lambda_=str(l),p=list(map(str,q)),value=str(v),capped=sum(x==1 for x in q),at_breakpoint=sum(x==1 and n*l==1 for n,x in zip(counts,q,strict=True)))
def report():
    targets=[F(1,100),F(1,4),F(1,2),F(2,3),F(4,5),F(99,100)]
    checks=cap=ties=0;by_size={}
    for k in range(2,7):
        total=0
        # Ordered vectors include permutations; deliberately evaluate all.
        for counts in product(range(1,5),repeat=k):
            for t in targets:
                c=certificate(counts,t);checks+=1;total+=1;cap+=c['capped']>0;ties+=c['at_breakpoint']>0
        by_size[str(k)]=total
    examples={'balanced_16':certificate([4]*4,F(4,5)),'imbalanced_16':certificate([1,1,1,13],F(4,5)),'exact_breakpoint':certificate([1,3],F(2,3)),'high_target':certificate([1,4,8,16],F(99,100))}
    return dict(schema='v36_dev184_macro_ba_optimizer_certificate_v1',scope='exact independent breakpoint constructor cross-check and per-case Dev183 complementarity certificate; no empirical independence or adopted criterion',checked_vectors=checks,capped_cases=cap,breakpoint_tie_cases=ties,by_class_count=by_size,targets=list(map(str,targets)),counts_range=[1,4],examples=examples,scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
