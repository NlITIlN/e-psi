"""Independent exact nominal coincidence enumeration; no rating independence claim."""
from fractions import Fraction as F
from itertools import product, permutations
import unittest
from machine_agreement_reference import alpha

def independent(rows):
    units=[[x for x in row if x is not None] for row in rows]
    active=[u for u in units if len(u)>=2]
    pooled=[x for u in active for x in u]
    n=len(pooled)
    if n==0:return None,None,None,0
    observed=sum((F(sum(x!=y for x,y in permutations(u,2)),len(u)-1) for u in active),F(0))/n
    expected=F(sum(x!=y for x,y in permutations(pooled,2)),n*(n-1))
    value=None if expected==0 else 1-observed/expected
    return observed,expected,value,n

def parse(x):return None if x is None else F(x)

class TestFormalF15(unittest.TestCase):
    def test_exhaustive_unequal_unit_sizes(self):
        labels=(None,0,1,2)
        n=0;undefined=0;negative=0
        for sizes in ((3,2),(4,2),(2,2,2)):
            for values in product(labels,repeat=sum(sizes)):
                rows=[];i=0
                for m in sizes:
                    rows.append(values[i:i+m]);i+=m
                obs,exp,a,count=independent(rows)
                got=alpha(rows)
                self.assertEqual((parse(got['Do']),parse(got['De']),parse(got['alpha']),got['pairable_ratings']),(obs,exp,a,count))
                self.assertEqual(parse(alpha([tuple(reversed(u)) for u in reversed(rows)])['alpha']),a)
                self.assertEqual(parse(alpha(rows+[(None,None,17)])['alpha']),a)
                if a is None:undefined+=1
                else:
                    self.assertLessEqual(a,1)
                    if a<0:negative+=1
                n+=1
        print('F15 ordered-pair matrices',n,'undefined',undefined,'negative',negative,'permutation and orphan checks',2*n)

    def test_exact_witnesses(self):
        cases=[([[0,1],[0,1]],F(-1,2)),([[0,0],[1,1]],F(1)),([[0,0],[0,0]],None),([[0,1],[0,1],[None,2]],F(-1,2)),([[None,None],[1,None]],None),([[0,0,1],[1,1]],F(1,3))]
        for rows,a in cases:
            self.assertEqual(parse(alpha(rows)['alpha']),a)
        print('F15 exact witnesses',len(cases))

if __name__=='__main__':unittest.main()
