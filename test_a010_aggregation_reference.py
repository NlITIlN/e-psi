import unittest
from fractions import Fraction as F
from a010_aggregation_reference import count_bin,joint_interval,witness,weighted_displayed
class AggregationTests(unittest.TestCase):
    def test_sed_exact_hypothetical(self):
        n=58131;a=count_bin(n,'.915','.001');b=count_bin(n,'.985','.001')
        self.assertEqual(a,(53161,53218));self.assertEqual(b,(57230,57288))
        self.assertEqual(joint_interval(n,a,b),(52260,53218))
        self.assertEqual(witness(n,a,b,52260),(52260,901,4970,0))
        self.assertEqual(witness(n,a,b,53218),(53218,0,4012,901))
        self.assertEqual(n*F('.915')*F('.985'),F(2095680681,40000))
        self.assertLess(F(52260,n),F('.9'))
    def test_all_joint_counts_constructible(self):
        n=58131;a=count_bin(n,'.915','.001');b=count_bin(n,'.985','.001')
        lo,hi=joint_interval(n,a,b)
        for j in range(lo,hi+1):
            x=witness(n,a,b,j);self.assertEqual(x[0],j)
        for j in (lo-1,hi+1):
            with self.assertRaises(ValueError):witness(n,a,b,j)
    def test_ties_even_and_impossible(self):
        self.assertEqual(count_bin(8,'.5','.25'),(3,5))
        self.assertEqual(count_bin(8,'.25','.25'),(2,2))
        self.assertEqual(count_bin(8,'.0','.25'),(0,1))
        self.assertEqual(count_bin(8,'1','.25'),(7,8))
        with self.assertRaises(ValueError):count_bin(1,'.5','.1')
    def test_exhaustive_rounding_and_tables(self):
        for n in range(1,9):
            bins={}
            for c in range(n+1):
                k=round(F(c,n)*4)
                bins.setdefault(k,[]).append(c)
            for k,counts in bins.items():
                self.assertEqual(count_bin(n,F(k,4),F(1,4)),(min(counts),max(counts)))
            for ka,aa in bins.items():
                for kb,bb in bins.items():
                    seen={j for a in aa for b in bb for j in range(max(0,a+b-n),min(a,b)+1)}
                    A=(min(aa),max(aa));B=(min(bb),max(bb));lo,hi=joint_interval(n,A,B)
                    self.assertEqual(seen,set(range(lo,hi+1)))
                    for j in seen:self.assertEqual(witness(n,A,B,j)[0],j)
    def test_weighted_displayed(self):
        self.assertEqual(weighted_displayed(['1.88','2.26'],[F(5,7),F(2,7)]),F(348,175))
        self.assertEqual(weighted_displayed(['1.88','2.26'],['.5','.5']),F(207,100))
        self.assertNotEqual(weighted_displayed(['1.88','2.26'],[F(5,7),F(2,7)]),F('1.99'))
        with self.assertRaises(ValueError):weighted_displayed(['1.88','2.26'],[1,1])
    def test_input_validation(self):
        for a,b in [((-1,2),(1,3)),((2,1),(1,3)),((1,5),(0,4)),((1,2.0),(1,3))]:
            with self.assertRaises(ValueError):joint_interval(4,a,b)
if __name__=="__main__":unittest.main()
