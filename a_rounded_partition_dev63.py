"""Dev63: rounded rates of an explicitly exhaustive, disjoint count partition."""
from a_rounded_count_dev62 import inverse_count


def partition(total, rates, step, policy, *, exhaustive_disjoint):
    """Integer feasibility, sharp marginal projections, and one feasible vector.

    Never assume a partition from percentages summing to one. 'unknown' is only
    a row-wise closed envelope, not a single coherent deterministic policy.
    """
    if exhaustive_disjoint is not True:
        raise ValueError('explicit exhaustive disjoint common-denominator partition required')
    if type(rates) not in (tuple,list) or not rates:
        raise ValueError('nonempty ordered categories')
    if policy not in ('even','up','unknown'):
        raise ValueError('explicit tie policy')
    bins=[inverse_count(total,y,step,policy) for y in rates]
    result={'tie_policy':policy,'rowwise_envelope_only':policy=='unknown',
            'feasible':False,'marginals':None,'witness':None}
    if any(not b['count'] for b in bins):return result
    lo=[b['first'] for b in bins];hi=[b['last'] for b in bins]
    L,H=sum(lo),sum(hi)
    if not L<=total<=H:return result
    marginal=[(max(a,total-H+b),min(b,total-L+a)) for a,b in zip(lo,hi)]
    wit=lo.copy();remaining=total-L
    for j in range(len(wit)):
        add=min(remaining,hi[j]-lo[j]);wit[j]+=add;remaining-=add
    assert remaining==0
    return dict(result,feasible=True,marginals=marginal,witness=wit)


def common_policy_candidates(total,rates,step,policies,*,exhaustive_disjoint):
    """Keep policy-specific feasible sets separate; never claim their hull is exact."""
    if type(policies) not in (tuple,list) or not policies or len(set(policies))!=len(policies) or any(t not in ('even','up') for t in policies):
        raise ValueError('nonempty distinct supported fixed policies required')
    by_policy={p:partition(total,rates,step,p,exhaustive_disjoint=exhaustive_disjoint) for p in policies}
    return {'any_feasible':any(r['feasible'] for r in by_policy.values()),'by_policy':by_policy}