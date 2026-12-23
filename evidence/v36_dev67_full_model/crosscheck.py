import json,sys
from pathlib import Path
from fractions import Fraction as F
import sympy as s
from itertools import product
p=Path(__file__).parent
k=json.loads((p/'key.json').read_text());checks={}
assert k['K7M4']==['3/7','4/7']; checks['prior']=True
weights=s.Matrix([s.Rational(3,7)*s.Rational(4,5),s.Rational(4,7)*s.Rational(1,3)]); assert [str(i/sum(weights)) for i in weights]==k['R2T9']; checks['posterior']=True
assert k['H6Q1']['interval']==['0','1'];checks['unknown_likelihood_endpoint_witnesses']=True
for n in (37,5):
 c=1-s.Rational(1,20)**s.Rational(1,n); assert abs(s.N(c,50)-s.Float(k['J8V3'][str(n)],50))<s.Float('1e-49');assert s.simplify((1-c)**n)==s.Rational(1,20)
checks['clopper_pearson_tail']=True
x=s.symbols('x');g=s.integrate(s.binomial(5,2)*x**2*(1-x)**3*12*x*(1-x)**2,(x,0,1));assert str(g)==k['P4D8']['beta_binomial'];checks['beta_binomial_integral']=True
# Alternative direct counts: unit disagreements 2/3,0,2/3 weighted by m=3,2,3.
Do=(s.Rational(2,3)*3+s.Rational(0)*2+s.Rational(2,3)*3)/8;De=s.Rational(2*3*5,8*7);assert str(Do)==k['N5B2']['Do'] and str(1-Do/De)==k['N5B2']['alpha'];checks['alpha_direct_weighted_disagreement']=True
# exact midpoint inequalities for half-even grid-index parity 3,3,4.
assert k['W1L7']['joint']==[[a,b,20-a-b] for a in range(21) for b in range(21-a) if 5<a<7 and 5<b<7 and 7<=20-a-b<=9];checks['partition_inequality']=True
# Analytic bounds for each possible count j of newly admitted cases.
lo=min(F(1,10+j) for j in range(5));hi=max(F(3+j,10+j) for j in range(5));assert str(lo)==k['F3C6']['lower'] and str(hi)==k['F3C6']['upper'];checks['selected_risk_bounds']=True
A,B,C=s.symbols('A B C');expr=s.And(s.Or(s.And(A,B,~C),s.And(A,~B,C),s.And(~A,B,C)),s.Implies(A,B),s.Implies(C,~A));assert sorted([list(map(int,[v[A],v[B],v[C]])) for v in s.satisfiable(expr,all_models=True)])==k['S9A5']['assignments'];checks['logic_sympy']=True
assert all(k['T6E2']['pair_counts'][j]==[1,1,1,1] for j in range(3)) and k['T6E2']['triple_all_one']=='0';checks['xor_uniform_pairs']=True
print(json.dumps(checks,sort_keys=True));assert len(checks)==10
