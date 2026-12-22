"""New structured B candidates: ordered sampling without replacement and continuous integration."""
from itertools import permutations
from math import comb
from fractions import Fraction as F
from b_structured_oracle_dev04 import structured
def two_red_probability(red,blue):
    if type(red) is not int or type(blue) is not int or min(red,blue)<0 or red+blue<2:raise ValueError("urn")
    n=red+blue
    # closed-form combination vs independent ordered index enumeration
    p=F(comb(red,2),comb(n,2)) if red>=2 else F(0)
    colors=[1]*red+[0]*blue
    q=F(sum(colors[i]==colors[j]==1 for i,j in permutations(range(n),2)),n*(n-1))
    if p!=q:raise ArithmeticError("ordered enumeration disagrees")
    return p
def triangular_tail(q):
    q=F(q)
    if not 0<=q<=1:raise ValueError("threshold")
    # Integrals of 2x and 2(1-x) over [q,1].
    h=1-q*q; alt=1-2*q+q*q
    # Exact trapezoid areas of the linear densities over interval.
    hh=(1-q)*(2*q+2)/2;aa=(1-q)*(2*(1-q)+0)/2
    if (h,alt)!=(hh,aa):raise ArithmeticError("densities disagree")
    return h,alt
def evaluate(p0,a,b):
    p={"H":p0,"notH":1-p0}
    d={"H":{"+":a,"-":1-a},"notH":{"+":b,"-":1-b}}
    return {arm:structured(p,d,"H",{e}) for arm,e in (("T+","+"),("T-","-"))}
def candidate_urn():
    return evaluate(F(3,10),two_red_probability(4,2),two_red_probability(3,3))
def candidate_triangle():
    return evaluate(F(2,5),*triangular_tail(F(3,4)))
