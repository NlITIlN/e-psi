"""Prospective independent endpoint witnesses across weighted rounding cells."""
from fractions import Fraction as F
from itertools import product
import unittest
from b_rounding_attainment_dev03 import image,cell
S=F(1,20)

def o(p):return p/(1-p)

class TestFormalF12(unittest.TestCase):
    def test_constructed_joint_witnesses(self):
        n=0
        # Both odd/even cells; variable signs, zero weights, independent coordinates.
        for ks in product((2,3,8),repeat=3):
            values={str(i):k*S for i,k in enumerate(ks)}
            for ws in ((F(1,2),F(-1,3),F(2,5)),(F(0),F(1),F(-1)),(F(0),F(0),F(0)),(F(-1),F(-1),F(-1))):
                weights=dict(zip(values,ws))
                for t in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                    targets=[]
                    for (key,k),w in zip(zip(values,ks),ws):
                        left=(F(k)-F(1,2))*S
                        right=(F(k)+F(1,2))*S
                        if w<0:left,right=right,left
                        p=left+t*(right-left)
                        targets.append((o(p),w))
                    result=image(values,weights,targets,step=S)
                    closed=all(k%2==0 or w==0 for k,w in zip(ks,ws))
                    self.assertTrue(result['closure_contains_target'])
                    self.assertEqual(result['lower_attained'],closed)
                    self.assertEqual(result['upper_attained'],closed)
                    self.assertEqual(result['exact_contains_target'],closed or 0<t<1)
                    self.assertEqual(result['closure_only'],not closed and t in (0,1))
                    n+=1
        print('F12 constructed joint witnesses',n)

    def test_cell_bounds_and_boundary_rejection(self):
        for k in range(1,20):
            p=k*S
            a,b,c=cell(p,S)
            self.assertEqual(a,(2*k-1)*S/2)
            self.assertEqual(b,(2*k+1)*S/2)
            self.assertEqual(c,k%2==0)
            for x in (a,b,(a+b)/2):
                out=image({'x':p},{'x':F(1)},[(o(x),F(1))],step=S)
                self.assertEqual(out['exact_contains_target'],a<x<b or k%2==0)
        for p in (F(0),F(1),F(1,3)):
            with self.assertRaises(ValueError):cell(p,S)
        self.assertTrue(image({}, {})['exact_contains_target'])
        print('F12 cell witnesses',57,'invalid cells',3,'empty',1)

if __name__=='__main__':unittest.main()
