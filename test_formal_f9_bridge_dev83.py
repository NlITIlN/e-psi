"""Prospective finite correspondence checks for the F9 Lean algorithm model.
No historical scoring or corpus admission.
"""
import unittest
from fractions import Fraction as F
from formal import reference_f7_log_bounds as impl

def floor_log2_positive(n):
    if type(n) is not int or n <= 0:
        raise ValueError("positive integer")
    a=0
    while 2**(a+1)<=n:
        a+=1
    return a

def binary_power(k):
    return F(2)**k

def small_closed_form(z,terms):
    t=(z-1)/(z+1)
    lo=2*sum((t**(2*i+1)/F(2*i+1) for i in range(terms)),F(0))
    hi=lo+2*t**(2*terms+1)/(F(2*terms+1)*(1-t*t))
    return lo,hi

def formal_mirror(a,b,terms):
    k0=floor_log2_positive(a)-floor_log2_positive(b)
    x=F(a,b)
    y=x/binary_power(k0)
    if not F(1,2)<=y<2:
        raise AssertionError("initial window")
    k,z=(k0-1,2*y) if y<1 else (k0,y)
    if not 1<=z<2 or x!=binary_power(k)*z:
        raise AssertionError("decomposition")
    l,h=small_closed_form(z,terms)
    u,v=small_closed_form(F(2),terms)
    return (l+k*u,h+k*v) if k>=0 else (l+k*v,h+k*u)

class TestFormalF9Bridge(unittest.TestCase):
    def test_exact_ratio_endpoints(self):
        raw={(a,b) for a in range(1,17) for b in range(1,17)}
        for e in (1,8,64,256):
            for a in (2**e-1,2**e,2**e+1):
                raw.update({(a,1),(1,a),(a,2**e),(2**e,a),(a,2**e+1)})
        # Fraction normalizes before impl.ln_bounds; preserve redundant raw ratio
        # as an independently checked equality, not independent evidence.
        for a,b in sorted(raw):
            x=F(a,b)
            self.assertEqual(floor_log2_positive(a)+1,a.bit_length())
            self.assertEqual(floor_log2_positive(b)+1,b.bit_length())
            for n in (1,3,24):
                with self.subTest(a=a,b=b,n=n):
                    self.assertEqual(impl.ln_bounds(x,n),formal_mirror(a,b,n))
        print("F9 exact raw numerator/denominator pairs",len(raw),"endpoints",len(raw)*3)

    def test_small_log_exact_loop(self):
        vals={F(1),F(2)}|{F(a,b) for b in range(1,15) for a in range(b,2*b+1)}
        for z in sorted(vals):
            for n in (1,3,24):
                self.assertEqual(impl.small_log(z,n),small_closed_form(z,n))
        print("F9 small-log inputs",len(vals),"evaluations",len(vals)*3)

    def test_scale_and_absolute_hulls(self):
        values=[F(i,3) for i in range(-8,9)]
        count=0
        for lo in values:
            for hi in values:
                if lo>hi:continue
                points=[lo,hi,(lo+hi)/2]
                if lo<=0<=hi:points.append(F(0))
                expected=(min(abs(x) for x in points),max(abs(x) for x in points))
                if not(lo<=0<=hi):
                    expected=tuple(sorted((abs(lo),abs(hi))))
                self.assertEqual(impl.abs_interval((lo,hi)),expected)
                for c in (F(-4),F(-1,3),F(0),F(2,3),F(3)):
                    self.assertEqual(impl.scale_interval((lo,hi),c),tuple(sorted((lo*c,hi*c))))
                    for x in points:self.assertTrue(expected[0]<=abs(x)<=expected[1])
                    count+=1
        print("F9 intervals",len(values)*(len(values)+1)//2,"scale evaluations",count)

    def test_compare_three_way(self):
        values=[F(i,4) for i in range(-8,9)]
        count=0
        for lo in values:
            for hi in values:
                if lo>hi:continue
                for threshold in values:
                    options={lo<=threshold,hi<=threshold}
                    expected=next(iter(options)) if len(options)==1 else None
                    self.assertIs(impl.compare_le((lo,hi),threshold),expected)
                    self.assertIs(impl.compare_gt((lo,hi),threshold),None if expected is None else not expected)
                    count+=1
        print("F9 threshold evaluations",count)

if __name__=="__main__":
    unittest.main()
