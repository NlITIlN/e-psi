"""Finite discrete reference for §8; new code, not the historical simulator."""
from fractions import Fraction as F
from math import comb


def binomial_tail(n, x, p, *, upper):
    """Inclusive tail, exact for rational p."""
    if type(n) is not int or type(x) is not int or not 0 <= x <= n:
        raise ValueError("require integer 0 <= x <= n")
    p = F(p)
    if not 0 <= p <= 1:
        raise ValueError("p must be in [0,1]")
    high, den = p.numerator, p.denominator
    low = den-high
    if high == 0:
        return F(int(not upper or x == 0))
    if low == 0:
        return F(int(upper or x == n))
    start, stop = (x,n) if upper else (0,x)
    term = comb(n,start)*high**start*low**(n-start)
    total = term
    for j in range(start,stop):
        term = term*(n-j)*high//((j+1)*low)
        total += term
    return F(total,den**n)


def cp_accepts(n, x, limit, *, bound, tail=F(1,20)):
    """Compare a one-sided CP bound with a limit without inverting numerically.

    For a central two-sided 95% interval use tail=1/40 explicitly instead.
    The parameter n counts independent units, not correlated paraphrases.
    """
    if type(n) is not int or type(x) is not int or not 0 < n or not 0 <= x <= n:
        raise ValueError("require integer 0 <= x <= n and n > 0")
    limit, tail = F(limit), F(tail)
    if not 0 <= limit <= 1 or not 0 < tail < 1:
        raise ValueError("invalid probability or tail")
    if bound == "upper":
        return limit == 1 or (x < n and binomial_tail(n,x,limit,upper=False) <= tail)
    if bound == "lower":
        return limit == 0 or (x > 0 and binomial_tail(n,x,limit,upper=True) <= tail)
    raise ValueError("bound must be upper or lower")


def beta_binomial_pmf(n, x, a, b):
    """Beta-binomial predictive mass using exact rising products."""
    if type(n) is not int or type(x) is not int or not 0 <= x <= n:
        raise ValueError("require integer 0 <= x <= n")
    a,b = F(a),F(b)
    if min(a,b) <= 0:
        raise ValueError("positive beta shapes required")
    result = F(comb(n,x))
    for j in range(n):
        result *= ((a+j) if j<x else (b+j-x))/(a+b+j)
    return result


def two_score_risk(n, k, early_p, test_early_p, *, smoothed):
    """Calibration scores {0,+inf}; test distribution can differ e.g. for TPR.

    Result: calibrated policy opens, joint open+adverse, adverse given open.
    Failed release never counts as a successful negative prediction.
    """
    if type(n) is not int or type(k) is not int or not 1 <= k <= n:
        raise ValueError("require integer 1 <= k <= n")
    p,q = F(early_p),F(test_early_p)
    if not (0 <= p <= 1 and 0 <= q <= 1):
        raise ValueError("invalid score probability")
    release = joint = F(0)
    for j in range(n-k+1):
        mass = comb(n,j)*p**j*(1-p)**(n-j)
        tie = F(n+1-k-j, n+1-j) if smoothed else F(0)
        release += mass
        joint += mass*(q+(1-q)*tie)
    return release, joint, joint/release if release else None


def fpr_gate(n, cap, true_fpr, *, tail=F(1,20)):
    """Return max allowed errors (-1 if no pass possible) and exact pass chance.

    A single preregistered FPR gate, independent negative holdout and fixed
    policy; true_fpr is an assumed scenario, not an estimate.
    """
    cap, true_fpr = F(cap), F(true_fpr)
    if not 0 < cap < 1 or not 0 <= true_fpr <= 1:
        raise ValueError("invalid FPR scenario")
    # Inclusive binomial lower tail grows monotonically with the error count.
    lo, hi = -1, n
    if not cp_accepts(n,0,cap,bound="upper",tail=tail):
        return -1,F(0)
    while hi-lo > 1:
        mid = (lo+hi)//2
        if cp_accepts(n,mid,cap,bound="upper",tail=tail):
            lo = mid
        else:
            hi = mid
    return lo,binomial_tail(n,lo,true_fpr,upper=False)


def fpr_missing_verdict_sensitivity(n, observed_fp, unresolved, cap, *, tail=F(1,20)):
    """Certification sensitivity for genuine unknown verdicts on known negatives."""
    if (type(n) is not int or type(observed_fp) is not int or type(unresolved) is not int
            or n <= 0 or min(observed_fp,unresolved) < 0 or observed_fp+unresolved > n):
        raise ValueError("invalid planned/error/unresolved counts")
    possible = cp_accepts(n,observed_fp,cap,bound="upper",tail=tail)
    robust = cp_accepts(n,observed_fp+unresolved,cap,bound="upper",tail=tail)
    return "robust_pass" if robust else "unresolved" if possible else "criterion_not_met"
