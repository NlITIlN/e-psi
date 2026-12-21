"""Small exact §8.2 reference; not the recovered Studio simulator or full runner."""
from fractions import Fraction as F
import math


def marginal_rank(n, q):
    if type(n) is not int or n < 1:
        raise ValueError("calibration size must be a positive integer")
    if type(q) not in (str, F, int):
        raise TypeError("use an exact rate, not a float")
    p = F(q)
    if not 0 < p < 1:
        raise ValueError("rate must be in (0,1)")
    return math.ceil((n+1)*(1-p))


def finite_threshold(ordered_inputs, k, *, smoothed=False):
    """Finite exact scores or explicit 'early' tokens; blocked returns None."""
    scores = tuple(ordered_inputs)
    if type(k) is not int or k < 1 or type(smoothed) is not bool:
        raise ValueError("invalid rank or tie mode")
    real = []
    early = 0
    for v in scores:
        if v == "early":
            early += 1
        elif type(v) in (int, F):
            real.append(F(v))
        else:
            raise ValueError("only exact finite scores and explicit early tokens")
    if k > len(real):
        return None
    t = sorted(real)[k-1]
    if not smoothed:
        return t, F(0)
    higher = early + sum(v > t for v in real)
    tied = sum(v == t for v in real)
    return t, F(len(scores)+1-k-higher, 1+tied)
