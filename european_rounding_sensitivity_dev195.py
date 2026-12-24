"""Independent exact LP cross-check of public displayed aggregate arithmetic.
The hypothetical rounding model is NOT an assertion about the agencies.
Local-only own-word numbers; no external dispatch, data training, or admission.
"""
from fractions import Fraction as F
import hashlib,json
from pathlib import Path
from sympy import Rational as R, symbols, __version__ as sympy_version
from sympy.solvers.simplex import lpmax, InfeasibleLPError

D=Path(__file__).resolve().parent
PINS={
 'evidence/v36_dev163_european_aggregate_intake.json':'4ffaf043415f69af54420d02b0e60b17e888f56f93bca4f76c92bd290d3abe78',
 'evidence/v36_dev168_european_reference_challenges.json':'074107faefd2b210d834676472e628b4ab34729674a7f00785b00828687021b0',
}
BASE=(F(517),F(38),F(208),F('43.0'))
NAMES=('generated_2024','increase_2014_to_2024','recycled_2014','displayed_rate_2014')
STEPS=(F(1),F(1),F(1),F('0.1'))
def f(v):return F(str(v))
def sha(b):return hashlib.sha256(b).hexdigest()
def check_witness(values,w):
    a,d,r,p=map(F,values);x,y,z,t=(F(w[k]) for k in ('generated_2024','generated_2014','recycled_2014','slack'))
    return (0<t<=1 and y>=1 and a-F(1,2)<=x<a+F(1,2) and d-F(1,2)<=x-y<d+F(1,2) and r-F(1,2)<=z<r+F(1,2) and p-F(1,20)<=100*z/y<p+F(1,20))
def solve2014(values):
    """Strict upper bounds represented by one common positive slack, capped at 1.
    LP infeasible or maximum slack zero implies no strict witness in this domain.
    All coefficients and candidates exact rationals; positive y fixed by physical units.
    """
    a,d,r,p=map(lambda x:R(str(x)),values);h=R(1,2);q=R(1,20)
    x,y,z,t=symbols('x y z t')
    c=[x>=a-h,x<=a+h-t,x-y>=d-h,x-y<=d+h-t,z>=r-h,z<=r+h-t,100*z>=(p-q)*y,100*z<=(p+q)*y-t,t>=0,t<=1,y>=1]
    try:opt,m=lpmax(t,c)
    except InfeasibleLPError:return dict(feasible=False,status='closed_relaxation_infeasible',witness=None)
    if opt<=0:return dict(feasible=False,status='strict_slack_zero',witness=None)
    w={k:str(m[v]) for k,v in zip(('generated_2024','generated_2014','recycled_2014','slack'),(x,y,z,t),strict=True)}
    if not check_witness(values,w):raise ValueError('invalid exact LP witness')
    return dict(feasible=True,status='strict_witness',witness=w,reported_rate_witness=str(100*F(w['recycled_2014'])/F(w['generated_2014'])))
def solve_ratio(g,r,p):
    x,z,t=symbols('x z t');g,r,p=map(lambda u:R(str(u)),(g,r,p));h=R(1,2);q=R(1,20)
    c=[x>=g-h,x<=g+h-t,z>=r-h,z<=r+h-t,100*z>=(p-q)*x,100*z<=(p+q)*x-t,t>=0,t<=1,x>=1]
    try:opt,m=lpmax(t,c)
    except InfeasibleLPError:return None
    if opt<=0:return None
    a,b=F(str(m[x])),F(str(m[z]));pr=100*b/a;g,r,p=map(f,(g,r,p));assert g-F(1,2)<=a<g+F(1,2) and r-F(1,2)<=b<r+F(1,2) and p-F(1,20)<=pr<p+F(1,20)
    return dict(generated=str(a),recycled=str(b),percent=str(pr),slack=str(opt))
def solve_motor(total,parts):
    total,parts=R(str(total)),list(map(lambda x:R(str(x)),parts));X=symbols('x:'+str(len(parts)));t=symbols('t');h=R(1,20)
    c=[sum(X)>=total-h,sum(X)<=total+h-t,t>=0,t<=1]
    for x,p in zip(X,parts,strict=True):c.extend((x>=p-h,x<=p+h-t))
    try:opt,m=lpmax(t,c)
    except InfeasibleLPError:return None
    if opt<=0:return None
    w=[F(str(m[x])) for x in X];p=[f(x) for x in parts];a=f(total);assert a-F(1,20)<=sum(w)<a+F(1,20) and all(y-F(1,20)<=x<y+F(1,20) for x,y in zip(w,p,strict=True))
    return dict(total=str(sum(w)),parts=list(map(str,w)),slack=str(opt))
def report():
    intake=json.loads((D/'evidence/v36_dev163_european_aggregate_intake.json').read_text(encoding='utf-8'));meta={}
    for name,pin in intake['original_and_policy_hashes'].items():
        p=D.parent/name;b=p.read_bytes();assert sha(b)==pin;meta[name]={'sha256':pin,'bytes':len(b)}
    for path,pin in PINS.items():
        if pin:assert sha((D/path).read_bytes())==pin
    # Only original factual aggregate numbers and explicit assumptions; no raw source repr copied.
    baseline=solve2014(BASE);assert baseline['feasible'] is False
    perturb=[]
    for i,name in enumerate(NAMES):
        for k in (-3,-2,-1,1,2,3):
            v=list(BASE);v[i]+=k*STEPS[i];r=solve2014(v);perturb.append(dict(field=name,display_steps=k,values=list(map(str,v)),**r))
    minima={n:min((abs(x['display_steps']) for x in perturb if x['field']==n and x['feasible']),default=None) for n in NAMES}
    # Constrained candidates, never edits to published values or inference of actual error.
    assert minima==dict(zip(NAMES,(2,2,1,2),strict=True))
    motor=solve_motor('342.6',['262.4','58.8','16.3','2.0','3.0']); ratios={y:solve_ratio(g,n,p) for y,g,n,p in [('2023',511,246,'48.0'),('2024',517,248,'48.1')]};assert motor and all(ratios.values())
    return dict(schema='v37_dev195_local_exact_lp_sensitivity_v1',scope='local-only aggregate factual arithmetic and own hypothetical assumptions, not a source correction, model inference, scientific sample or legal clearance',sympy_version=sympy_version,source_hashes=meta,reference_pins={k:sha((D/k).read_bytes()) for k in PINS},baseline_values=list(map(str,BASE)),baseline=baseline,strict_interval_convention='half-open nearest; common positive slack equivalent to simultaneous finite strict inequalities',candidate_perturbations=perturb,minimum_abs_display_steps_in_prespecified_grid=minima,dfT_hypothetical_witness=motor,eurostat_ratio_witnesses=ratios,actual_source_error_proven=False,actual_cause_identified=False,material_use_clearance=False,independent_semantic_review=False,scientific_admission=False,source_dispatch=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
