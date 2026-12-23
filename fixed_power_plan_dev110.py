"""Prospective Level-1 C fixed design power and A classwise sufficient illustration.
No acceptance, no new criterion, no data, no calibration or holdout.
"""
from fractions import Fraction as F
from r13_exact_reference import cp_accepts,binomial_tail,fpr_gate
def require(ok,msg):
    if not ok:raise ValueError(msg)
def design(nneg,npos,true_fpr,true_tpr,alpha=F(1,20)):
    require(type(nneg) is int and nneg>0 and type(npos) is int and npos>0,'positive family counts')
    true_fpr,true_tpr,alpha=map(F,(true_fpr,true_tpr,alpha))
    # RC1 Level 1 C: FPR upper <= .10; TPR lower >= .50.
    kneg,pneg=fpr_gate(nneg,F(1,10),true_fpr,tail=alpha)
    kfn,ppos=fpr_gate(npos,F(1,2),1-true_tpr,tail=alpha)
    return dict(nneg=nneg,npos=npos,max_fp=kneg,min_tp=npos-kfn if kfn>=0 else None,
        pneg=pneg,ppos=ppos,independent_joint_power=pneg*ppos,dependence_lower=max(F(0),pneg+ppos-1),dependence_upper=min(pneg,ppos))
def optimize(true_fpr,true_tpr,target=F(4,5),max_each=200,*,dependence_robust=False):
    require(type(max_each) is int and 1<=max_each<=1000,'explicit sample search limit')
    true_fpr,true_tpr,target=map(F,(true_fpr,true_tpr,target))
    require(0<target<1 and type(dependence_robust) is bool,'design target')
    neg=[fpr_gate(n,F(1,10),true_fpr)[1] for n in range(1,max_each+1)]
    pos=[fpr_gate(n,F(1,2),1-true_tpr)[1] for n in range(1,max_each+1)]
    best=None
    for a,pn in enumerate(neg,1):
        for b,pp in enumerate(pos,1):
            if best is not None and a+b>best[0]+best[1]:continue
            val=max(F(0),pn+pp-1) if dependence_robust else pn*pp
            if val>=target and (best is None or (a+b,a,b)<(sum(best),*best)):best=(a,b)
    return None if best is None else design(*best,true_fpr,true_tpr)
def per_class_all_correct(classes,recall_floor=F(4,5),alpha=F(1,20)):
    require(type(classes) is int and classes>0,'class count')
    recall_floor,alpha=map(F,(recall_floor,alpha))
    require(0<recall_floor<1 and 0<alpha<1,'floor and tail')
    return next(n for n in range(1,3000) if cp_accepts(n,n,recall_floor,bound='lower',tail=alpha/classes))
def enc(obj):
    if type(obj) is F:return str(obj)
    if type(obj) is dict:return {k:enc(v) for k,v in obj.items()}
    if type(obj) is list:return [enc(v) for v in obj]
    return obj
def report():
    rows=[]
    for p,q in ((F(1,50),F(3,4)),(F(1,20),F(4,5))):
        for robust in (False,True):
            rows.append(dict(true_fpr=p,true_tpr=q,target=F(4,5),dependence_robust=robust,optimum=optimize(p,q,dependence_robust=robust)))
    return enc(dict(schema='v36_dev110_fixed_power_plan_v1',scope='hypothetical fixed independent negative and positive families for C, existing RC1 Level1 thresholds',hypothetical_power_scenarios=rows,
        minimal_zero_fp=29,minimal_all_positive_tp=5,scenario_n29_n5=design(29,5,F(1,50),F(3,4)),
        classwise_sufficient_A={'classes':4,'recall_floor':'4/5','per_class_tail':'1/80','all_correct_n_each':per_class_all_correct(4),'criterion':'simultaneous classwise lower bound is sufficient, not required for macro BA; not adopted'},
        phase1_pilot_families=[12,15],phase1_pilot_fpr_certification_possible=False,
        not_scientific_acceptance=True,scientific_admission=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False))
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
