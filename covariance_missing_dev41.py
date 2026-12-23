"""Finite missing-data covariance support; descriptive, no imputation or population claim."""
from fractions import Fraction as F
from itertools import product
from collections import Counter

def cov(rows):
    n=len(rows)
    if n<2:return None
    if any(len(r)!=2 or any(type(v) is not F for v in r) for r in rows):raise ValueError('exact bivariate rows')
    a=sum(x for x,y in rows);b=sum(y for x,y in rows)
    return ((n*sum(x*x for x,y in rows)-a*a)/F(n*(n-1)),
            (n*sum(y*y for x,y in rows)-b*b)/F(n*(n-1)),
            (n*sum(x*y for x,y in rows)-a*b)/F(n*(n-1)))
def corr_class(v):
    if v is None:return None
    a,b,c=v
    if a<0 or b<0 or c*c>a*b:raise ValueError('invalid covariance')
    if not a or not b:return None
    return ((c>0)-(c<0), c*c/(a*b))
def support(rows,grid):
    grid=tuple(grid)
    if not grid or len(set(grid))!=len(grid) or any(type(x) is not F for x in grid):raise ValueError('grid')
    if len(rows)<2 or any(len(r)!=2 or any(v is not None and type(v) is not F for v in r) for r in rows):raise ValueError('planned roster')
    # Finite completions, no probability weights. Distinct outcomes can have different
    # multiplicities; as always, these are counts, not a probability distribution.
    unknown=[(i,j) for i,r in enumerate(rows) for j,v in enumerate(r) if v is None]
    out=Counter()
    for vals in product(grid,repeat=len(unknown)):
        full=[list(r) for r in rows]
        for (i,j),v in zip(unknown,vals):full[i][j]=v
        v=cov(full);out[(v,corr_class(v))]+=1
    return out

def pairwise_observed(rows):
    d=len(rows[0]);out={}
    for i in range(d):
        for j in range(i,d):
            pair=[(r[i],r[j]) for r in rows if r[i] is not None and r[j] is not None]
            out[(i,j)]=corr_class(cov(pair))
    return out

def det3(a):
    return a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0])

def checks():
    def ff(x):return None if x is None else F(x)
    rows=[tuple(map(ff,x)) for x in [(0,0,None),(1,1,None),(0,None,0),(1,None,1),(None,0,1),(None,1,0)]]
    p=pairwise_observed(rows)
    assert p[0,1]==(1,F(1)) and p[0,2]==(1,F(1)) and p[1,2]==(-1,F(1))
    matrix=[[F(1),F(1),F(1)],[F(1),F(1),F(-1)],[F(1),F(-1),F(1)]]
    assert det3(matrix)==-4
    roster=[(F(1,5),F(1,5)),(F(4,5),F(4,5)),(None,None),(None,None)]
    s=support(roster,[F(0),F(1,2),F(1)])
    vs={v[2] for v,r in s};signs={r[0] for v,r in s if r is not None}
    assert min(vs)==-F(8,75) and max(vs)==F(17,75)
    assert signs=={-1,1} # exact grid does not attain zero in this specific roster
    # independent direct centered formula verifies closed form for all complete cells.
    n=0
    for a,b,c,d in product([F(0),F(1,2),F(1)],repeat=4):
        x=[(roster[0]),(roster[1]),(a,b),(c,d)];mx=sum(z[0] for z in x)/4;my=sum(z[1] for z in x)/4
        explicit=(sum((u-mx)**2 for u,v in x)/3,sum((v-my)**2 for u,v in x)/3,sum((u-mx)*(v-my) for u,v in x)/3)
        assert explicit==cov(x);n+=1
    # All three-row rosters over a 3-point grid plus missing. Independent
    # full-grid candidate filtering reconstructs the exact support/multiplicity.
    grid=(F(0),F(1,2),F(1));complete=[]
    for vals in product(grid,repeat=6):
        rr=[vals[i:i+2] for i in range(0,6,2)];v=cov(rr);complete.append((vals,(v,corr_class(v))))
    fixtures=total=0
    for vals in product((*grid,None),repeat=6):
        rr=[vals[i:i+2] for i in range(0,6,2)]
        a=support(rr,grid);b=Counter(x for full,x in complete if all(z is None or z==y for z,y in zip(vals,full)))
        assert a==b;fixtures+=1;total+=sum(a.values())
    return dict(all_three_row_rosters=fixtures,all_filtered_completions=total,pairwise_matrix_determinant='-4',pairwise_matrix_not_psd=True,complete_case_corr='1',
        finite_completions=sum(s.values()),distinct_cov_corr=len(s),covariance_min=str(min(vs)),covariance_max=str(max(vs)),
        possible_nonzero_corr_signs=sorted(signs),direct_centered_checks=n,
        no_probabilities_assigned=True,scientific_acceptance=False,model_training=False)
