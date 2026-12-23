"""Structured pair-heterogeneous covariance and Gaussian information; prospective."""
from fractions import Fraction as F
from itertools import product
from math import ceil

def require_params(w,b,g,r,m):
    if any(type(x) is not F for x in (w,b,g,r)) or type(m) is not int or m<1:raise ValueError('exact parameters')
    if any(abs(x)>1 for x in (w,b,g,r)):raise ValueError('correlation range')

def moments(w,b,g,r,m):
    require_params(w,b,g,r,m)
    c=r+(1-r)/m;L=1+w+4*b
    psd=(1-w>=0 and 1+w-2*b>=0 and L>=0 and c>=0 and (m==1 or 1-r>=0) and L*c>=6*g*g)
    if not psd:return dict(psd=False)
    A=(1+w)/2+r-2*g;v=A+(1-r)/m;cov=b+c-2*g
    if v<0 or abs(cov)>v:raise ArithmeticError('PSD implication')
    return dict(psd=True,A=A,control_mean_variance=c,bias_variance=v,bias_covariance=cov,
                bias_corr=cov/v if v else None,objective=(6+m)*v)

def direct(w,b,g,r,m):
    require_params(w,b,g,r,m)
    n=6+m
    matrix=[[F(1) if i==j else (w if i//2==j//2 else b) if i<6 and j<6 else r if i>=6 and j>=6 else g
             for j in range(n)] for i in range(n)]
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
    return dict(psd=True,A=v-(1-r)/m,control_mean_variance=c,bias_variance=v,
                bias_covariance=cov,bias_corr=cov/v if v else None,objective=(6+m)*v)

def all_m_psd(w,b,g,r):
    require_params(w,b,g,r,1)
    return 0<=r<=1 and 1-w>=0 and 1+w-2*b>=0 and (1+w+4*b)>=0 and (1+w+4*b)*r>=6*g*g

def optimal_all_m(w,b,g,r):
    if not all_m_psd(w,b,g,r):return dict(status='not_all_m_psd',minimizers=None,infimum=None)
    A=(1+w)/2+r-2*g;B=1-r
    if A<0:raise ArithmeticError('all-m PSD implication')
    if A==0:
        return dict(status='every_positive_integer' if B==0 else 'infimum_not_attained',minimizers=None,infimum=B)
    # First nonnegative discrete increment, monotone; exact and no arbitrary cap.
    m=1
    while A < 6*B/F(m*(m+1)):m+=1
    winners=(m,m+1) if A==6*B/F(m*(m+1)) else (m,)
    return dict(status='finite_minimum',minimizers=winners,infimum=(6+m)*(A+B/m))

def gaussian_info(r,m,B=1):
    if type(r) is not F or type(m) is not int or m<2 or type(B) is not int or B<1 or not -F(1,m-1)<r<1:
        raise ValueError('interior Gaussian covariance, m>=2, B>=1')
    # Fisher matrix for parameter (log variance, rho): eigenvalues of derivative
    # of log covariance are (m-1)/lambda+ and -1/lambda-, repeated m-1.
    lp=1+(m-1)*r;lm=1-r
    v=[F(m-1)/lp]+[-F(1)/lm]*(m-1)
    i00=F(m,2);i01=sum(v)/2;i11=sum(q*q for q in v)/2
    eff=i11-i01*i01/i00
    direct=1/(eff*B);closed=2*lm*lm*lp*lp/(m*(m-1)*B)
    if direct!=closed:raise ArithmeticError('Fisher formula')
    return direct

def checks():
    n=ok=0
    for w,b,g,r,m in product([F(-1),F(-1,2),F(0),F(1,2),F(1)],
        [F(-1,2),F(-1,4),F(0),F(1,4),F(1,2),F(1)],
        [F(-1,2),F(-1,4),F(0),F(1,4),F(1,2)], [F(-1),F(-1,2),F(0),F(1,2),F(1)],range(1,6)):
        a=moments(w,b,g,r,m);d=direct(w,b,g,r,m)
        assert a==d,(w,b,g,r,m,a,d);n+=1;ok+=a['psd']
    x=optimal_all_m(F(0),F(1,2),F(1,2),F(1,2))
    assert x==dict(status='infimum_not_attained',minimizers=None,infimum=F(1,2))
    y=optimal_all_m(F(0),F(1,3),F(1,4),F(1,4))
    assert y['minimizers']==(4,) and y['infimum']==F(35,8)
    z=optimal_all_m(F(1),F(1),F(1),F(1))
    assert z['status']=='every_positive_integer' and z['infimum']==0
    for r in (F(1,10),F(1,2),F(9,10)):
        q=optimal_all_m(r,r,r,r);assert q['minimizers']==(3,4)
    nn=0
    for m in range(2,11):
        for r in [F(i,20) for i in range(20)]:
            for B in (1,7):gaussian_info(r,m,B);nn+=1
    need=[]
    for r in (F(1,4),F(1,2)):
        v=gaussian_info(r,3);blocks=ceil(F(196,100)**2*v/F(1,10)**2)
        need.append(dict(rho=str(r),variance_coefficient=str(v),asymptotic_blocks=blocks))
    assert [x['asymptotic_blocks'] for x in need]==[163,129]
    return dict(matrix_fixtures=n,psd_fixtures=ok,fisher_fixtures=nn,
        no_finite_minimizer_infimum=str(x['infimum']),upward_shift_minimizer=list(y['minimizers']),
        upward_shift_objective=str(y['infimum']),all_integer_minimizers_zero_variance=True,
        gaussian_information_hypothetical=need,observed_covariance=None,production_policy_changed=False,
        scientific_acceptance=False)