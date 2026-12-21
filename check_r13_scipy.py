"""Optional independent numerical comparison of exact reference with SciPy."""
from fractions import Fraction as F
from math import isclose

import scipy
from scipy.stats import beta, betabinom

from r13_exact_reference import beta_binomial_pmf, cp_accepts


def main():
    cp_count = near = predictive = 0
    for n in (1, 2, 5, 12, 30, 75, 150, 300):
        for x in range(n+1):
            for tail in (F(1,20), F(1,40)):
                lower = beta.ppf(float(tail), x, n-x+1) if x else 0
                upper = beta.ppf(1-float(tail), x+1, n-x) if x<n else 1
                for direction, endpoint in (("lower",lower),("upper",upper)):
                    for limit in (F(1,100), F(1,50), F(1,10), F(1,2), F(4,5)):
                        d = endpoint - float(limit)
                        if abs(d)<1e-12:
                            near += 1
                            continue
                        expected = d>=0 if direction=="lower" else d<=0
                        if cp_accepts(n,x,limit,bound=direction,tail=tail) != expected:
                            raise AssertionError((n,x,tail,direction,limit,endpoint))
                        cp_count += 1
            if n<=75:
                for a,b in ((1,1),(2,3),(F(1,2),F(3,2))):
                    exact = beta_binomial_pmf(n,x,a,b)
                    if not isclose(float(exact),float(betabinom.pmf(x,n,float(a),float(b))),
                                   rel_tol=2e-12,abs_tol=1e-15):
                        raise AssertionError((n,x,a,b))
                    predictive += 1
    print(f"SciPy {scipy.__version__}: CP comparisons {cp_count}, near ties skipped {near}; beta-binomial comparisons {predictive}")


if __name__ == "__main__":
    main()
