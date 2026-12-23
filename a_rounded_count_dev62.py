"""Dev62: conditional exact inversion of a rounded proportion to integer counts."""
from fractions import Fraction as F

def exact(value):
    if type(value) not in (int,str,F):
        raise ValueError("use exact integer, string or Fraction")
    return F(value)

def inverse_count(total,rate,step,ties):
    """Return all feasible integer counts as an inclusive interval; nearest-step assumption is explicit.

    rate is displayed proportion in [0,1]. step=1/D for integer D>=1. Ties:
    even = nearest half-even, up = nearest half-up (nonnegative), unknown = closed
    envelope of either tie choice. This does not infer a source's publication policy.
    """
    if type(total) is not int or total<=0:raise ValueError("positive integer denominator")
    y,h=exact(rate),exact(step)
    if not 0<h<=1 or not 0<=y<=1 or (1/h).denominator!=1 or (y/h).denominator!=1:
        raise ValueError("displayed value outside reciprocal grid")
    if ties not in ("even","up","unknown"):raise ValueError("explicit tie policy")
    D=int(1/h);i=int(y/h);a=(2*i-1)*total;b=(2*i+1)*total;den=2*D
    lower_closed=ties in ("up","unknown") or (ties=="even" and i%2==0)
    upper_closed=ties=="unknown" or (ties=="even" and i%2==0)
    lo=-(-a//den) if lower_closed else a//den+1
    hi=b//den if upper_closed else -(-b//den)-1
    lo=max(0,lo);hi=min(total,hi)
    n=max(0,hi-lo+1)
    return dict(first=lo if n else None,last=hi if n else None,count=n,
                identification="impossible" if n==0 else "unique" if n==1 else "set_identified",
                nearest_assumed=True,tie_policy=ties)