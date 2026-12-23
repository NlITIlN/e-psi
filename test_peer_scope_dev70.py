"""Dev70: exact post-hoc diagnostics, not independent evaluation items."""
import unittest
from fractions import Fraction as F
from itertools import product


def attainable_risk():
    return {F(1+u+v,10+a) for a in range(5) for u in range(3) for v in range(a+1)}


def enumeration_risk():
    # 0=not admitted; 1=admitted non-adverse; 2=admitted adverse
    return {F(1+sum(u)+sum(x==2 for x in extra),10+sum(x!=0 for x in extra))
            for u in product((0,1), repeat=2) for extra in product((0,1,2),repeat=4)}


class TestPeerScopeDev70(unittest.TestCase):
    def test_bounds_not_identified_set(self):
        a=attainable_risk()
        self.assertEqual(a,enumeration_risk())
        self.assertEqual((min(a),max(a)),(F(1,14),F(1,2)))
        self.assertTrue(min(a)<F(3,40)<max(a))
        self.assertNotIn(F(3,40),a)
        self.assertEqual(len(a),25)

    def test_blanket_vs_partial_impute(self):
        both_missing_zero={F(1,10+a) for a in range(5)}
        only_definitely_admitted_unknown_zero={F(1+v,10+a) for a in range(5) for v in range(a+1)}
        self.assertEqual(max(both_missing_zero),F(1,10))
        self.assertEqual(max(only_definitely_admitted_unknown_zero),F(5,14))

    def test_cluster_classification_and_dependence(self):
        # Same two opportunity marginals 1/2, but an OR failure rule does not
        # identify cluster risk without joint law. AND gives another estimand.
        xor={(0,1):F(1,2),(1,0):F(1,2)}
        equal={(0,0):F(1,2),(1,1):F(1,2)}
        independent={x:F(1,4) for x in product((0,1),repeat=2)}
        for law,or_risk,and_risk in [(xor,F(1),F(0)),(equal,F(1,2),F(1,2)),(independent,F(3,4),F(1,4))]:
            self.assertEqual([sum(p for x,p in law.items() if x[i]) for i in range(2)],[F(1,2)]*2)
            self.assertEqual(sum(p for x,p in law.items() if any(x)),or_risk)
            self.assertEqual(sum(p for x,p in law.items() if all(x)),and_risk)
        self.assertNotEqual(F(1,2),F(1)-(1-F(1,2))**2)

    def test_pairwise_independence_still_constrains_conditionals(self):
        # All pairwise fair joint tables fix a one-dimensional family, not
        # unrestricted conditionals. t=P(111); P(110)=1/4-t, etc.
        for t in (F(0),F(1,20),F(1,8),F(1,4)):
            law={x:(t if sum(x)%2 else F(1,4)-t) for x in product((0,1),repeat=3)}
            self.assertEqual(sum(law.values()),1)
            for i,j in ((0,1),(0,2),(1,2)):
                for a,b in product((0,1),repeat=2):
                    self.assertEqual(sum(p for x,p in law.items() if x[i]==a and x[j]==b),F(1,4))
            conditional={(u,v):law[u,v,1]/F(1,4) for u,v in product((0,1),repeat=2)}
            for u in (0,1): self.assertEqual(conditional[u,0]+conditional[u,1],1)
            for v in (0,1): self.assertEqual(conditional[0,v]+conditional[1,v],1)
        # Example violating pairwise constraints: P(W=1|U,V)=1 everywhere.
        self.assertNotEqual(F(1)+F(1),1)
if __name__=='__main__':unittest.main()
