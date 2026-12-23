"""Independent Z3 check of constraints and sharp marginal endpoints."""
import z3
from fractions import Fraction as F
from random import Random
from a_rounded_partition_dev63 import partition
rng=Random(17063)
count=0
for _ in range(120):
 N=rng.randint(1,10**9);D=rng.choice([10,100,1000]);m=rng.randint(2,7)
 cuts=sorted([0,D]+[rng.randint(0,D) for _ in range(m-1)])
 inds=[b-a for a,b in zip(cuts,cuts[1:])]
 inds[rng.randrange(m)]=max(0,min(D,inds[rng.randrange(m)] + rng.choice([-1,0,1])))
 for p in ('even','up','unknown'):
  ks=[z3.Int('k'+str(j)) for j in range(m)]; s=z3.Solver();s.add(z3.Sum(ks)==N)
  for k,i in zip(ks,inds):
   x=2*D*k;a=(2*i-1)*N;b=(2*i+1)*N
   s.add(k>=0,k<=N,x>=a if p in ('up','unknown') or i%2==0 else x>a,x<=b if p=='unknown' or (p=='even' and i%2==0) else x<b)
  r=partition(N,[F(i,D) for i in inds],F(1,D),p,exhaustive_disjoint=True)
  assert (s.check()==z3.sat)==r['feasible']
  if r['feasible']:
   for k,(l,h) in zip(ks,r['marginals']):
    for c,expected in [(k<l,z3.unsat),(k>h,z3.unsat),(k==l,z3.sat),(k==h,z3.sat)]:
     s.push();s.add(c);assert s.check()==expected;s.pop()
  count+=1
print('Z3 exact feasibility and sharp bounds:',count)