"""Prospective §3.2 F0 status/denominator reference; not historical test renumbering."""
from fractions import Fraction as F
from itertools import product
from collections import Counter

STATUS=('not_triggered','pending','fulfilled','breach','review_required','not_observed')

def status(*,observed,trigger,deadline_elapsed,satisfied):
    if type(observed) is not bool or any(x is not None and type(x) is not bool for x in (trigger,deadline_elapsed,satisfied)):raise ValueError('boolean evidence')
    if not observed:
        if any(x is not None for x in (trigger,deadline_elapsed,satisfied)):raise ValueError('unobserved branch cannot have outcome evidence')
        return 'not_observed'
    if trigger is False:
        if satisfied is not None:raise ValueError('post-trigger fulfillment not applicable')
        return 'not_triggered'
    if trigger is None:return 'review_required'
    if satisfied is True:return 'fulfilled'
    if deadline_elapsed is False:return 'pending'
    if deadline_elapsed is True and satisfied is False:return 'breach'
    return 'review_required'

def resolved_rate(states):
    if not states or any(x not in STATUS for x in states):raise ValueError('invalid roster')
    c=Counter(states);r=c['breach']+c['fulfilled'];n=len(states)
    return dict(counts=dict(c),planned=n,resolved=r,resolved_fraction=F(r,n),resolved_breach_rate=F(c['breach'],r) if r else None)

def future_bounds(states,unresolved):
    """Unrestricted completion of explicitly selected statuses only. Others fixed.
    Each selected row may remain unresolved, resolve fulfilled or resolve breach."""
    r=resolved_rate(states)
    if not set(unresolved)<=set(STATUS)-{'breach','fulfilled','not_triggered'}:raise ValueError('invalid candidate status')
    b=r['counts'].get('breach',0);f=r['counts'].get('fulfilled',0);u=sum(s in unresolved for s in states);d=b+f
    if d+u==0:return dict(bounds=None,undefined_possible=True,unknown=u)
    return dict(bounds=(F(b,d+u),F(b+u,d+u)),undefined_possible=d==0,unknown=u)

def future_direct(states,unresolved):
    r=resolved_rate(states);b=r['counts'].get('breach',0);f=r['counts'].get('fulfilled',0);u=sum(s in unresolved for s in states);pts=set();undefined=False
    for a in product((0,1,2),repeat=u):
        cb=b+a.count(1);cf=f+a.count(2)
        if cb+cf:pts.add(F(cb,cb+cf))
        else:undefined=True
    return dict(bounds=(min(pts),max(pts)) if pts else None,undefined_possible=undefined,unknown=u)

def weighted_commitment(weights,evidence):
    if not weights or len(weights)!=len(evidence) or any(not isinstance(w,F) or w<=0 for w in weights) or any(x is not None and type(x) is not bool for x in evidence):raise ValueError('planned positive weights and verified state')
    n=sum(weights);v=sum(w for w,x in zip(weights,evidence) if x is True);u=sum(w for w,x in zip(weights,evidence) if x is None)
    return dict(verified_fraction=v/n,unknown_fraction=u/n,coverage_bounds=(v/n,(v+u)/n))

def checks():
    assert status(observed=False,trigger=None,deadline_elapsed=None,satisfied=None)=='not_observed'
    assert status(observed=True,trigger=None,deadline_elapsed=True,satisfied=None)=='review_required'
    assert status(observed=True,trigger=True,deadline_elapsed=True,satisfied=None)=='review_required'
    assert status(observed=True,trigger=True,deadline_elapsed=False,satisfied=False)=='pending'
    assert status(observed=True,trigger=True,deadline_elapsed=True,satisfied=False)=='breach'
    assert status(observed=True,trigger=True,deadline_elapsed=False,satisfied=True)=='fulfilled'
    assert status(observed=True,trigger=False,deadline_elapsed=True,satisfied=None)=='not_triggered'
    counts=0;assignments=0
    for n in range(1,6):
        for rows in product(STATUS,repeat=n):
            unresolved={'pending','review_required','not_observed'}
            b=future_bounds(rows,unresolved);d=future_direct(rows,unresolved)
            if b!=d:raise ArithmeticError('conditional bounds')
            counts+=1;assignments+=3**b['unknown']
    s=['breach','fulfilled','pending','review_required','not_observed','not_triggered']
    assert future_bounds(s,{'pending','review_required','not_observed'})['bounds']==(F(1,5),F(4,5))
    assert resolved_rate(s)['resolved_breach_rate']==F(1,2)
    assert resolved_rate(['pending','not_observed'])['resolved_breach_rate'] is None
    assert future_bounds(['pending'],{'pending'})==dict(bounds=(F(0),F(1)),undefined_possible=True,unknown=1)
    w=weighted_commitment([F(3),F(1),F(2)],[True,False,None]);assert w['coverage_bounds']==(F(1,2),F(5,6))
    return dict(fixtures=counts,assignments=assignments,example_resolved_rate='1/2',example_future_bounds=['1/5','4/5'],weighted_coverage=['1/2','5/6'])
if __name__=='__main__':print(checks())
