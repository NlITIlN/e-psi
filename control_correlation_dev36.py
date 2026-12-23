"""Prospective sensitivity of Section 4.3 control repetition to common correlation.

Unit variance; six treatment arms mutually independent and independent of controls.
Controls equicorrelated with rho >= 0. No claim these assumptions hold on models.
"""
from fractions import Fraction as F

def valid(rho,m):
    if type(rho) is not F or not 0<=rho<=1 or type(m) is not int or m<1:
        raise ValueError('rho must be an exact fraction in [0,1], m positive integer')

def moments(rho,m):
    valid(rho,m)
    c=rho+(1-rho)/m
    v=F(1,2)+c
    return dict(control_mean_variance=c,bias_variance=v,bias_covariance=c,
                bias_correlation=c/v,objective=(6+m)*v)

def optimum(rho):
    valid(rho,1)
    # J(m+1)-J(m) = (1/2+rho) - 6(1-rho)/(m(m+1)).
    # It increases with m, so first nonnegative difference finds all minimizers.
    m=1
    while True:
        delta=F(1,2)+rho-6*(1-rho)/F(m*(m+1))
        if delta>0:return (m,)
        if delta==0:return (m,m+1)
        m+=1

def direct_covariance(rho,m):
    valid(rho,m)
    # Explicit covariance sum on T+,T-,F+,F-,W+,W-,C1..Cm.
    # bT and bF use disjoint treatment pairs and a common control mean.
    def cov(i,j):
        return F(1) if i==j else rho if i>=6 and j>=6 else F(0)
    wt=[F(1,2),F(1,2),0,0,0,0]+[-F(1,m)]*m
    wf=[0,0,F(1,2),F(1,2),0,0]+[-F(1,m)]*m
    wc=[0]*6+[F(1,m)]*m
    def bilinear(x,y):
        return sum(a*b*cov(i,j) for i,a in enumerate(x) for j,b in enumerate(y) if a and b)
    return bilinear(wc,wc),bilinear(wt,wt),bilinear(wt,wf)

def checks():
    n=c=0
    for i in range(1001):
        rho=F(i,1000); objs={m:moments(rho,m)['objective'] for m in range(1,31)}
        assert optimum(rho)==tuple(m for m,v in objs.items() if v==min(objs.values()))
        n+=1
        for m in (1,2,3,4,8):
            v=moments(rho,m);actual=direct_covariance(rho,m)
            assert actual==(v['control_mean_variance'],v['bias_variance'],v['bias_covariance'])
            c+=1
    ex=[]
    for rho in (F(0),F(1,8),F(1,4),F(1,2),F(5,8),F(1)):
        r=moments(rho,3)
        ex.append(dict(rho=str(rho),optimal_controls=list(optimum(rho)),
                       three_control_moments={k:str(v) for k,v in r.items()}))
    return dict(rho_grid_cases=n,explicit_covariance_checks=c,examples=ex,
                thresholds=['rho=0: 3 or 4','0<rho<1/4: 3','rho=1/4: 2 or 3',
                            '1/4<rho<5/8: 2','rho=5/8: 1 or 2','rho>5/8: 1'],
                observed_rho=None,production_policy_changed=False,scientific_acceptance=False)