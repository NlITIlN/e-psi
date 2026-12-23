from fractions import Fraction as F
from itertools import product
from math import comb,factorial
import json
from decimal import Decimal as D, localcontext

def beta_int(a,b):return F(factorial(a-1)*factorial(b-1),factorial(a+b-1))
def compute():
 p=F(3,7); x=p*F(4,5); y=(1-p)*F(1,3)
 out={'K7M4': [str(p), str(1-p)], 'R2T9':[str(x/(x+y)),str(y/(x+y))],
      'H6Q1': {'identified':False,'witnesses':[[1,0,'1'],[0,1,'0']],'interval':['0','1']}}
 with localcontext() as c:
  c.prec=60
  out['J8V3']={str(n):str(1-(D('0.05').ln()/n).exp()) for n in (37,5)}
 out['P4D8']={'beta_binomial':str(comb(5,2)*beta_int(4,6)/beta_int(2,3)), 'plug_in':str(comb(5,2)*F(2,5)**2*F(3,5)**3)}
 units=[['A','A','B'],['B','B'],['A','B','B'],['A']]; o={(a,b):F(0) for a,b in product('AB',repeat=2)}
 for u in units:
  if len(u)>1:
   for i,x in enumerate(u):
    for j,y in enumerate(u):
     if i!=j:o[x,y]+=F(1,len(u)-1)
 n=sum(o.values());a=o['A','A']+o['A','B'];b=n-a;do=(o['A','B']+o['B','A'])/n;de=2*a*b/(n*(n-1));out['N5B2']={'matrix':[[str(o['A','A']),str(o['A','B'])],[str(o['B','A']),str(o['B','B'])]],'n':str(n),'Do':str(do),'De':str(de),'alpha':str(1-do/de)}
 bins=[[k for k in range(21) if round(F(k*10,20))==i] for i in [3,3,4]];out['W1L7']={'individual_bins':bins,'joint':[list(x) for x in product(*bins) if sum(x)==20]}
 possible=[]
 for known_unknowns in product((0,1),repeat=2):
  for extra in product((0,1,2),repeat=4): # not admitted, admitted nonadverse, admitted adverse
   possible.append((F(1+sum(known_unknowns)+extra.count(2),10+sum(x!=0 for x in extra)),known_unknowns,extra))
 out['F3C6']={'lower':str(min(x[0] for x in possible)),'upper':str(max(x[0] for x in possible)),'lower_witness':min(possible)[1:],'upper_witness':max(possible)[1:]}
 out['S9A5']={'assignments':[list(x) for x in product((0,1),repeat=3) if sum(x)==2 and (not x[0] or x[1]) and (not x[2] or not x[0])],'forced':{'B':1}}
 z=[(u,v,u^v) for u,v in product((0,1),repeat=2)];out['T6E2']={'pair_counts':[[sum(t[i]==a and t[j]==b for t in z) for a,b in product((0,1),repeat=2)] for i,j in [(0,1),(0,2),(1,2)]],'triple_all_one':str(F(z.count((1,1,1)),4)),'mutual_independence_product':'1/8'}
 return out
if __name__=='__main__':print(json.dumps(compute(),sort_keys=True,separators=(',',':')))
