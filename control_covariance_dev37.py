"""Prospective common-covariance sensitivity; no estimated correlation or policy change."""
from fractions import Fraction as F
from itertools import product

def params(tau,rho,delta,m):
    if any(type(x) is not F for x in (tau,rho,delta)) or type(m) is not int or m<1:
        raise ValueError('exact fractions and positive integer count')
    if not -F(1,5)<=tau<=1 or not 0<=rho<=1 or not -1<=delta<=1:
        raise ValueError('parameter range')
    return rho+(1-rho)/m

def moments(tau,rho,delta,m):
    c=params(tau,rho,delta,m)
    psd=(1+5*tau)*c>=6*delta**2
    if not psd:return dict(psd=False)
    v=(1+tau)/2+c-2*delta
    cov=tau+c-2*delta
    if v<0 or abs(cov)>v:raise ArithmeticError('PSD implication')
    return dict(psd=True,control_mean_variance=c,bias_variance=v,bias_covariance=cov,
                bias_correlation=cov/v if v else None,objective=(6+m)*v)

def direct(tau,rho,delta,m):
    params(tau,rho,delta,m)
    n=6+m
    matrix=[[F(1) if i==j else tau if i<6 and j<6 else rho if i>=6 and j>=6 else delta
             for j in range(n)] for i in range(n)]
    # PSD by exact symmetric elimination; a zero diagonal in a PSD matrix
    # forces its whole row to be zero. No floating eigentolerance.
    a=[row[:] for row in matrix]
    for i in range(n):
        d=a[i][i]
        if d<0 or (d==0 and any(a[i][j] for j in range(i+1,n))):return dict(psd=False)
        if d:
            for k in range(i+1,n):
                for j in range(i+1,n):a[k][j]-=a[k][i]*a[i][j]/d
    wt=[F(1,2),F(1,2),0,0,0,0]+[-F(1,m)]*m
    wf=[0,0,F(1,2),F(1,2),0,0]+[-F(1,m)]*m
    wc=[0]*6+[F(1,m)]*m
    def bilinear(x,y):return sum(u*v*matrix[i][j] for i,u in enumerate(x) for j,v in enumerate(y) if u and v)
    c=bilinear(wc,wc);v=bilinear(wt,wt);cov=bilinear(wt,wf)
    return dict(psd=True,control_mean_variance=c,bias_variance=v,bias_covariance=cov,
                bias_correlation=cov/v if v else None,objective=(6+m)*v)

def finite_optimum(tau,rho,delta,counts):
    counts=tuple(counts)
    if not counts or len(set(counts))!=len(counts):raise ValueError('nonempty distinct candidate counts')
    candidates={m:moments(tau,rho,delta,m) for m in counts}
    valid={m:v['objective'] for m,v in candidates.items() if v['psd']}
    return dict(admissible=sorted(valid),minimizers=sorted(m for m,v in valid.items() if v==min(valid.values())) if valid else [],
                objective=min(valid.values()) if valid else None)

def checks():
    total=valid=0
    for t,r,d,m in product([F(-1,5),F(-1,10),F(0),F(1,2),F(1)], [F(0),F(1,4),F(1,2),F(1)], [F(x,20) for x in range(-20,21,2)],range(1,7)):
        a=moments(t,r,d,m);b=direct(t,r,d,m)
        assert a==b,(t,r,d,m,a,b)
        total+=1;valid+=a['psd']
    example=[]
    for d in (-F(7,25),F(0),F(7,25)):
        q=finite_optimum(F(0),F(1,2),d,range(1,31))
        example.append(dict(delta=str(d),minimizers=q['minimizers'],objective=str(q['objective'])))
    # finite design validity changes with m; for rho=0 and delta=1/4,
    # c=1/m and 6delta^2<=1/m gives m<=2. No extrapolation beyond PSD.
    finite=finite_optimum(F(0),F(0),F(1,4),range(1,7))
    assert finite['admissible']==[1,2]
    deg=moments(F(1),F(1),F(1),3)
    assert deg['psd'] and deg['bias_variance']==0 and deg['bias_correlation'] is None
    return dict(matrix_fixtures=total,psd_fixtures=valid,counterexamples=example,
                finite_only_admissible=finite['admissible'],undefined_correlation_at_zero_variance=True,
                observed_covariance=None,production_policy_changed=False,scientific_acceptance=False)
