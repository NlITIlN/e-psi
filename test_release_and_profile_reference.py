"""Independent exact regressions; no historical runner or real model output."""
from fractions import Fraction as F
from itertools import product
import unittest

from r13_exact_reference import fpr_gate


def linear_bounds(cells, coefficients):
    """Bounds for a fixed contrast of disjoint fully planned binary cells."""
    if len(cells) != len(coefficients):
        raise ValueError("mismatched contrast")
    lo = hi = F(0)
    for (n,x,u), w in zip(cells,coefficients):
        if not (n > 0 and min(x,u) >= 0 and x+u <= n):
            raise ValueError("inconsistent denominator and counts")
        p, q = F(x,n), F(x+u,n)
        lo += min(w*p,w*q)
        hi += max(w*p,w*q)
    return lo,hi


def tv(p,q):
    return sum(abs(x-y) for x,y in zip(p,q))/2


def panel(intervals):
    if not intervals or any(not 0<=l<=a<=u<=1 for l,a,u in intervals):
        raise ValueError("invalid panels")
    def score(scores):
        return 1-max(max(F(0),2*a-1) for a in scores)
    ls, ps, us = zip(*intervals)
    return score(ps),(score(us),score(ls))


class ReleaseAndProfileReference(unittest.TestCase):
    def test_feasibility_floors_are_low_power(self):
        for cap,n in ((F(1,10),29),(F(1,50),149),(F(1,100),299)):
            self.assertEqual(fpr_gate(n-1,cap,cap/2),(-1,F(0)))
            k,p = fpr_gate(n,cap,cap/2)
            self.assertEqual(k,0)
            self.assertEqual(p,(1-cap/2)**n)
            self.assertTrue(F(22,100)<p<F(23,100))

    def test_first_crossing_not_monotonic_power(self):
        for cap,start,stop,errors in ((F(1,10),29,179,11),(F(1,50),149,969,12),
                                      (F(1,100),299,1941,12)):
            first = next(n for n in range(start,stop+1) if fpr_gate(n,cap,cap/2)[1] >= F(4,5))
            self.assertEqual((first,fpr_gate(first,cap,cap/2)[0]),(stop,errors))
        k,p = fpr_gate(189,F(1,10),F(1,20))
        self.assertEqual(k,11)
        self.assertTrue(F(76,100)<p<F(77,100))

    def test_manski_did_matches_enumeration_and_can_cross_zero(self):
        # Adverse: (11,01,10,00), followed by neutral (11,01,10,00).
        cells = [(4,1,1),(4,1,0),(4,2,1),(4,0,1)] + [(4,1,0)]*4
        weights = [1,-1,-1,1,-1,1,1,-1]
        lower,upper = linear_bounds(cells,weights)
        completions = [sum(w*F(x+extra,n) for w,(n,x,_),extra in zip(weights,cells,c))
                       for c in product(*(range(u+1) for n,x,u in cells))]
        self.assertEqual((lower,upper),(min(completions),max(completions)))
        self.assertEqual((lower,upper),(-F(3,4),F(0)))
        self.assertFalse(upper < 0)

    def test_observed_mix_can_reverse_positive_effect_in_each_stratum(self):
        # Loss risk is higher by .1 in each matched audience stratum.
        # Completed cases overrepresent opposite strata in the two Z arms.
        treated = [F(1,5),F(4,5)]
        control = [F(1,10),F(7,10)]
        standardized = sum(t-c for t,c in zip(treated,control))/2
        observed = ((9*treated[0]+treated[1])-(control[0]+9*control[1]))/10
        self.assertEqual(standardized,F(1,10))
        self.assertEqual(observed,-F(19,50))

    def test_path_distance_can_reach_two_not_one(self):
        p,q = (F(1),F(0)),(F(0),F(1))
        delta = tuple(x-y for x,y in zip(p,q))
        reversed_delta = tuple(-x for x in delta)
        self.assertEqual(tv(p,q),1)
        self.assertEqual(tv(delta,reversed_delta),2)

    def test_panel_interval_uses_max_and_reverses_endpoints(self):
        intervals = [(F(1,2),F(3,5),F(7,10)),(F(3,5),F(7,10),F(9,10))]
        estimate,(lo,hi) = panel(intervals)
        self.assertEqual((estimate,lo,hi),(F(3,5),F(1,5),F(4,5)))
        extrema = [panel([(x,x,x),(y,y,y)])[0]
                   for x in (F(1,2),F(7,10)) for y in (F(3,5),F(9,10))]
        self.assertEqual((lo,hi),(min(extrema),max(extrema)))
        with self.assertRaises(ValueError):
            panel([])
