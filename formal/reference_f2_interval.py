"""Prospective exact interval rounding; no floating or historical-result reinterpretation."""
from fractions import Fraction as F
import json

def rounded_interval(lo: F, hi: F, step: F) -> tuple[F, ...]:
    """All feasible nearest-grid outputs for closed [lo, hi]; exact ties-to-even."""
    if any(type(x) is not F for x in (lo, hi, step)):
        raise TypeError("exact Fraction endpoints and step required")
    if not (0 <= lo <= hi <= 1 and 0 < step <= 1 and (1/step).denominator == 1):
        raise ValueError("closed probability interval and 1/n grid required")
    result = []
    for i in range(int(1/step)+1):
        center = i*step
        l, r = center-step/2, center+step/2
        # The checked input interval already clips the unrestricted cells to [0,1].
        if (lo <= r and l <= hi) if i%2 == 0 else (lo < r and l < hi):
            result.append(center)
    return tuple(result)

def independent_oracle(lo, hi, step):
    points = sorted({lo, hi} | { (F(i)+F(1,2))*step
                     for i in range(int(1/step)) if lo <= (F(i)+F(1,2))*step <= hi })
    probes = points + [(a+b)/2 for a,b in zip(points,points[1:])]
    grid = [i*step for i in range(int(1/step)+1)]
    return tuple(sorted({min(grid,key=lambda v:(abs(v-x),int(v/step)%2)) for x in probes}))

def run():
    checks = 0
    for n in (1,2,5,10,20):
        step=F(1,n)
        xs=[F(i,4*n) for i in range(4*n+1)]
        for a,lo in enumerate(xs):
            for hi in xs[a:]:
                assert rounded_interval(lo,hi,step) == independent_oracle(lo,hi,step), (lo,hi,step)
                checks += 1
    edge = F(3,40)
    eps = F(1,10**18)
    step = F(1,20)
    cases = [(edge,edge,(F(1,10),)),
             (edge-eps,edge-eps,(F(1,20),)),
             (edge+eps,edge+eps,(F(1,10),)),
             (edge-eps,edge+eps,(F(1,20),F(1,10))),
             (F(0),F(0),(F(0),)),(F(1),F(1),(F(1),))]
    for lo,hi,expected in cases:
        assert rounded_interval(lo,hi,step) == expected
        assert independent_oracle(lo,hi,step) == expected
    for args,err in [((0.075,F(1,10),step),TypeError),((F(-1,10),F(1),step),ValueError),
                     ((F(1),F(0),step),ValueError),((F(0),F(1),F(0)),ValueError),
                     ((F(0),F(1),F(3,10)),ValueError)]:
        try: rounded_interval(*args)
        except err: pass
        else: raise AssertionError(args)
    return dict(exhaustive_intervals=checks,near_tie_and_boundary_cases=len(cases),rejected_inputs=5,
                scope="exact Fraction endpoints; all feasible grid values; independent oracle partitions by boundaries; no claim about computed float provenance")

if __name__ == "__main__": print(json.dumps(run(),indent=2))
