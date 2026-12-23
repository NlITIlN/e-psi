"""Prospective BEA displayed-rate exact arithmetic under explicitly hypothetical rounding."""
from fractions import Fraction as F

def nearest_cell(display,step=F(1,10)):
    if type(display) is not F or type(step) is not F or step<=0 or display/step!=int(display/step):
        raise ValueError("display grid")
    # Positive half-up assumed in this particular diagnostic, not source's exact policy.
    if display<step/2:raise ValueError("positive cell only")
    return display-step/2,display+step/2 # lower inclusive, upper exclusive

def intersect(a,b):
    lo=max(a[0],b[0]);hi=min(a[1],b[1])
    return (lo,hi) if lo<hi else None

def annual(q):
    if type(q) is not F or q<=-100:raise ValueError("rate")
    return 100*((1+q/100)**4-1)

def checks():
    gdp=nearest_cell(F('2.4'));gdi=nearest_cell(F('4.5'));prior=nearest_cell(F('2.3'))
    avg=((gdp[0]+gdi[0])/2,(gdp[1]+gdi[1])/2)
    reported_avg=nearest_cell(F('3.5'));overlap=intersect(avg,reported_avg)
    assert avg==(F('3.4'),F('3.5')) and overlap==(F('3.45'),F('3.5'))
    q=nearest_cell(F('0.6'));assert annual(q[0])<gdp[0]<gdp[1]<annual(q[1])
    # Difference and ratio extrema are open for these two adjacent cells.
    delta=(gdp[0]-prior[1],gdp[1]-prior[0])
    rel=((gdp[0]/prior[1]-1)*100,(gdp[1]/prior[0]-1)*100)
    assert delta==(0,F('0.2')) and rel==(0,F(80,9))
    # If additionally assuming nearest-tenth rounding of separately reported
    # positive revision 0.1 pp, intersect the difference support with its cell.
    constrained=intersect(delta,nearest_cell(F('0.1')))
    assert constrained==(F('0.05'),F('0.15'))
    return dict(assumption='hypothetical positive nearest-tenth half-up; not verified BEA hidden inputs',
        displayed_average='69/20',reported_average='7/2',possible_hidden_average_half_open=list(map(str,avg)),
        average_overlap_half_open=list(map(str,overlap)),
        quarter_display_0_6_consistent_for_all_annual_cell=True,
        revision_pp_open=list(map(str,delta)),relative_revision_percent_open=list(map(str,rel)),
        separately_rounded_revision_conditional_half_open=list(map(str,constrained)),
        no_underlying_exact_claim=True,scientific_acceptance=False)
