from fractions import Fraction as F
from itertools import product
import math,unittest
from a_rounded_partition_dev63 import partition,common_policy_candidates

def oracle(total,indices,D,policy):
    out=[]
    for a in range(total+1):
        for b in range(total-a+1):
            k=(a,b,total-a-b)
            v=[F(x*D,total) for x in k]
            if policy=='even': valid=tuple(map(round,v))==indices
            elif policy=='up':valid=tuple(math.floor(x+F(1,2)) for x in v)==indices
            else:valid=all(abs(x-i)<=F(1,2) for x,i in zip(v,indices))
            if valid:out.append(k)
    return out

class TestPartition(unittest.TestCase):
    def test_incoherent_tie_choices(self):
        rates=['.2','.3','.5']; kw={'exhaustive_disjoint':True}
        e=partition(4,rates,'.1','unknown',**kw)
        self.assertTrue(e['rowwise_envelope_only']); self.assertEqual(e['witness'],[1,1,2])
        self.assertFalse(common_policy_candidates(4,rates,'.1',['even','up'],**kw)['any_feasible'])
    def test_all_individual_feasible_but_joint_impossible(self):
        self.assertFalse(partition(10,['.6','.6'],'.1','even',exhaustive_disjoint=True)['feasible'])
    def test_tightening(self):
        r=partition(1000,['.2','.3','.51'],'.01','even',exhaustive_disjoint=True)
        self.assertTrue(r['feasible']); self.assertTrue(all(b-a<10 for a,b in r['marginals']));self.assertEqual(sum(r['witness']),1000)
    def test_exhaustive(self):
        for n in range(1,13):
            for D in (2,4,5):
                for y in product(range(D+1),repeat=3):
                    for p in ('even','up','unknown'):
                        res=partition(n,[F(i,D) for i in y],F(1,D),p,exhaustive_disjoint=True)
                        truth=oracle(n,y,D,p)
                        self.assertEqual(res['feasible'],bool(truth),(n,D,y,p))
                        if truth:
                            self.assertIn(tuple(res['witness']),truth)
                            self.assertEqual(res['marginals'],[(min(x[j] for x in truth),max(x[j] for x in truth)) for j in range(3)])
    def test_explicit_scope(self):
        with self.assertRaises(ValueError):partition(10,['.5','.5'],'.1','even',exhaustive_disjoint=False)
        with self.assertRaises(ValueError):common_policy_candidates(10,['.5','.5'],'.1',['unknown'],exhaustive_disjoint=True)
if __name__=='__main__':unittest.main()