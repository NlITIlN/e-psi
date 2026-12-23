"""Independent exact grouped urn vs actual beta-binomial loop correspondence."""
from fractions import Fraction as F
import unittest
from r13_exact_reference import beta_binomial_pmf

def next_row(row,a,b):
    n=len(row)-1
    out=[F(0)]*(n+2)
    for k,m in enumerate(row):
        out[k]+=m*(b+n-k)/(a+b+n)
        out[k+1]+=m*(a+k)/(a+b+n)
    return out

class TestFormalF14(unittest.TestCase):
    def test_grouped_path_mass(self):
        pairs=((F(1),F(1)),(F(2),F(3)),(F(1,2),F(7,3)),(F(1,97),F(1,13)),(F(97),F(1,11)),(F(5,2),F(5,2)))
        comparisons=normalized=0
        for a,b in pairs:
            row=[F(1)]
            for n in range(33):
                self.assertEqual(sum(row),1)
                self.assertTrue(all(v>=0 for v in row))
                actual=[beta_binomial_pmf(n,k,a,b) for k in range(n+1)]
                self.assertEqual(actual,row)
                self.assertEqual(sum(actual),1)
                mirrored=[beta_binomial_pmf(n,n-k,b,a) for k in range(n+1)]
                self.assertEqual(mirrored,row)
                comparisons+=2*(n+1)
                normalized+=1
                row=next_row(row,a,b)
        print('F14 grouped and mirrored comparisons',comparisons,'normalizations',normalized)

    def test_closed_witness_and_invalid(self):
        self.assertEqual([beta_binomial_pmf(2,k,1,1) for k in range(3)],[F(1,3)]*3)
        self.assertEqual([beta_binomial_pmf(2,k,2,3) for k in range(3)],[F(2,5),F(2,5),F(1,5)])
        self.assertEqual(beta_binomial_pmf(0,0,F(1,100),F(1,7)),1)
        for args in [(2,3,1,1),(-1,0,1,1),(2,1,0,1),(2,1,1,-1)]:
            with self.assertRaises(ValueError):beta_binomial_pmf(*args)
        print('F14 exact witnesses',7,'invalid cases',4)

if __name__=='__main__':unittest.main()
