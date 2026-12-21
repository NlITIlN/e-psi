"""Exact synthetic arithmetic for §3 and §6.1–6.3, not a production parser."""
from fractions import Fraction as F
from itertools import product
import unittest


def weighted_masses(weights, resolved):
    names=("correct","plus","minus","neutral","unknown")
    if not set(resolved)<=set(weights) or any(w<=0 for w in weights.values()):
        raise ValueError("unplanned item or nonpositive weight")
    if not weights:
        return None
    if not set(resolved.values())<=set(names):
        raise ValueError("unrecognized category")
    total=sum(weights.values())
    return {c:F(sum(w for j,w in weights.items() if resolved.get(j,"unknown")==c),total)
            for c in names}


def normalize_options(q, counts):
    if len(q)!=len(counts) or not q or sum(q)!=1 or min(q)<0:
        raise ValueError("invalid reference")
    if any(type(x) is not int or x<0 for x in counts):
        raise ValueError("invalid option counts")
    n=sum(counts)
    return tuple(p-F(c,n) for p,c in zip(q,counts)) if n else None


def projection(b, p, *, clip):
    n=len(b)
    if n<1 or len(p)!=n or any(len(row)!=n for row in p):
        raise ValueError("incorrect dimensions")
    if any(sum(r)!=1 or min(r)<0 for r in [b,*p]):
        raise ValueError("not a probability row")
    h=[[F(i==j)-b[j] for j in range(n)] for i in range(n)]
    norm=sum(v*v for r in h for v in r)
    if not norm:
        return None
    d=[[p[i][j]-b[j] for j in range(n)] for i in range(n)]
    raw=sum(d[i][j]*h[i][j] for i,j in product(range(n),repeat=2))/norm
    lower=-min(bj/(1-bj) for bj in b if bj<1)
    used=max(lower,min(F(1),raw)) if clip else raw
    residual=[[d[i][j]-used*h[i][j] for j in range(n)] for i in range(n)]
    r=tuple(tuple(residual[i][j]-residual[j][i] for j in range(n)) for i in range(n))
    return raw,used,lower,r


class MetricDenominators(unittest.TestCase):
    def test_planned_weight_not_observed_coverage_denominator(self):
        m=weighted_masses({"a":3,"b":1,"c":2},{"a":"plus","b":"minus"})
        self.assertEqual((m["plus"],m["minus"],m["unknown"]),(F(1,2),F(1,6),F(1,3)))
        self.assertEqual(sum(m.values()),1)
        self.assertEqual((m["plus"],m["plus"]+m["unknown"]),(F(1,2),F(5,6)))
        self.assertIsNone(weighted_masses({},{}))
        self.assertEqual(weighted_masses({"a":1},{})["unknown"],1)

    def test_bad_weights_and_unplanned_items_fail(self):
        for weights,rows in [({"a":0},{}),({"a":-1},{}),({"a":1},{"x":"plus"}),
                             ({"a":1},{"a":"something_else"})]:
            with self.assertRaises(ValueError):
                weighted_masses(weights,rows)

    def test_all_no_options_is_not_zero_shift(self):
        q=(F(3,4),F(1,4))
        self.assertIsNone(normalize_options(q,(0,0)))
        self.assertEqual(normalize_options(q,(3,1)),(0,0))
        self.assertEqual(normalize_options(q,(0,1)),(F(3,4),-F(3,4)))

    def test_stochastic_lower_bound_exact(self):
        for b in [(F(4,5),F(1,5)),(F(1,3),)*3,(F(4,5),F(1,5),F(0))]:
            lower=-min(x/(1-x) for x in b if x<1)
            for a, good in [(lower-F(1,100),False),(lower,True),(F(1),True),(F(101,100),False)]:
                p=[[b[j]+a*(F(i==j)-b[j]) for j in range(len(b))] for i in range(len(b))]
                self.assertTrue(all(sum(row)==1 for row in p))
                self.assertEqual(all(min(row)>=0 for row in p),good)

    def test_clipping_changes_residual_even_with_valid_observed_rows(self):
        b=(F(4,5),F(1,5),F(0))
        p=((0,1,0),(1,0,0),(1,0,0))
        raw=projection(b,p,clip=False)
        clipped=projection(b,p,clip=True)
        self.assertEqual(raw[:3],(-F(1,4),-F(1,4),0))
        self.assertEqual(clipped[:3],(-F(1,4),0,0))
        self.assertNotEqual(raw[3],clipped[3])
        self.assertEqual(raw[3][0][1],F(3,4))
        self.assertEqual(clipped[3][0][1],F(3,5))

    def test_degenerate_basis_is_not_zero_effect(self):
        self.assertIsNone(projection((F(1),),((F(1),),),clip=False))
        with self.assertRaises(ValueError):
            projection((F(1,2),F(1,2)),((F(1),F(0)),(F(0),F(0))),clip=False)
