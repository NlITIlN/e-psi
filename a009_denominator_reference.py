"""Exact arithmetic for selected public statistical summaries; not new model inference."""
from fractions import Fraction as F
def rounded_product_hull(published_share,published_mean,share_step,mean_step):
    p,x,dp,dx=map(F,(published_share,published_mean,share_step,mean_step))
    if not 0<p<1 or x<=0 or dp<=0 or dx<=0:raise ValueError("positive interior values required")
    if p-dp/2<0 or p+dp/2>1 or x-dx/2<0:raise ValueError("nonpositive interval")
    return ((p-dp/2)*(x-dx/2),(p+dp/2)*(x+dx/2))
def nearest_integer_count_interval(total,rate,step):
    """Integer counts strictly inside half-step bin, and endpoints if integral.
    Closure bounds only: tie convention at integral midpoint requires separate policy.
    """
    if type(total) is not int or total<=0:raise ValueError("total")
    r,s=F(rate),F(step)
    if s<=0 or not 0<r<1 or r-s/2<0 or r+s/2>1:raise ValueError("rate")
    a,b=total*(r-s/2),total*(r+s/2)
    lo=-(-a.numerator//a.denominator);hi=b.numerator//b.denominator
    return dict(lo=lo,hi=hi,lower_endpoint_integral=a.denominator==1,upper_endpoint_integral=b.denominator==1)
