"""Independent finite verification of Dev207 using SymPy's polynomial minimizer and Dev26."""
from itertools import product
from fractions import Fraction as F
import sympy as sp
from static_adapter_dev207 import measure,sha
from static_mixture_dev26 import mixture
def plan_from_cells(k,cells,weights):
    ax=[f"fictional-a{i}" for i in range(k)]
    st=[f"fictional-s{i}" for i in range(len(weights))]
    p=dict(schema="dev207_fictional_static_plan_v1",axes=ax,strata=st,weights=dict(zip(st,map(str,weights))),target=[str(F(1,k))]*k,slots=[])
    rr=[]
    for row,groups in zip(["baseline"]+ax,cells,strict=True):
        for s,grp in zip(st,groups,strict=True):
            counts,ref,out,missing=grp
            labels=[("valid",cat) for cat,n in zip(ax,counts,strict=True) for _ in range(n)]+[("refusal",None)]*ref+[("outside",None)]*out+[("absent",None)]*missing
            for status,cat in labels:
                i="fictional-slot-"+str(len(p["slots"]));p["slots"].append(dict(id=i,row=row,stratum=s))
                if status!="absent":rr.append(dict(id=i,status=status,category=cat))
    return p,rr
def compositions(k,n):
    if k==1:return [(n,)]
    return [(v,*r) for v in range(n+1) for r in compositions(k-1,n-v)]
def independent_projection(b,pmat):
    # Polynomial minimization, not direct reuse of the adapter's dot-product formula.
    k=len(b);B=sp.ones(k,1)*sp.Matrix([list(b)]);H=sp.eye(k)-B
    P=sp.Matrix(pmat);a=sp.Symbol("a")
    R=P-(B+a*H)
    polynomial=sp.Poly(sp.expand(sum(x*x for x in R)),a)
    if polynomial.coeff_monomial(a**2)==0:return None
    sol=sp.solve(sp.diff(polynomial.as_expr(),a),a);assert len(sol)==1
    optimum=sol[0];E=R.subs(a,optimum);A=E-E.T
    assert sp.trace(E.T*H)==0
    return F(optimum),[[F(E[i,j]) for j in range(k)] for i in range(k)],[[F(A[i,j]) for j in range(k)] for i in range(k)]
def verify():
    matrices=0;negative=0;clipped_diff=0;zero_basis=0
    for k,n in [(1,1),(2,1),(2,2),(2,3),(3,1)]:
        choices=compositions(k,n)
        for rowcounts in product(choices,repeat=k+1):
            cells=[[ (v,1,1,0) ] for v in rowcounts]
            p,r=plan_from_cells(k,cells,[F(1)]);z=measure(p,r,sha(p))
            expected=[tuple(F(c,n) for c in v) for v in rowcounts]
            assert z["b"]==expected[0] and z["pmat"]==expected[1:]
            q=independent_projection(expected[0],expected[1:]);matrices+=1
            if q is None:
                assert z["projection"] is None and z["projection_null_reason"]=="degenerate_basis";zero_basis+=1
            else:
                x=z["projection"];assert (x["a_ols"],x["residual"],x["antisymmetric"])==q
                negative+=x["a_ols"]<0;clipped_diff+=x["a_ols"]!=x["clipped_alternative_diagnostic"]
    # Fixed positive/zero weights, one unresolved or empty cell, compare conservative
    # adapter against explicit finite support. For unresolved positive cells don't
    # claim singleton, even if a particular support happens to coincide.
    complete=masked=zero_weight_cases=0
    opts=[((1,0),0,0,0),((0,1),0,0,0),((2,0),1,0,0),((0,0),1,0,0),((0,0),0,1,0),((1,0),0,0,1),((0,0),0,0,1)]
    for w in [(F(1,2),F(1,2)),(F(1),F(0)),(F(0),F(1))]:
        for cells in product(opts,repeat=2):
            p,r=plan_from_cells(2,[cells]*3,w);z=measure(p,r,sha(p));b=z["b"]
            supp=mixture(list(cells),w,(F(1,2),F(1,2)))
            should_mask=any(wi and (g[3] or sum(g[0])==0) for wi,g in zip(w,cells))
            if should_mask:
                assert b is None and z["projection"] is None;masked+=1
            else:
                assert {x[0] for x in supp}=={b} and z["tv"] in {x[1] for x in supp};complete+=1
            zero_weight_cases+=0 in w
    return dict(sympy=sp.__version__,exact_matrix_cases=matrices,negative_projection_cases=negative,clipping_would_change_alpha_cases=clipped_diff,degenerate_basis_cases=zero_basis,mixture_cases=complete+masked,complete=complete,masked=masked,zero_weight_cases=zero_weight_cases,scientific_actual_n=0,historical_ids_closed=0)
if __name__=="__main__":print(verify())
