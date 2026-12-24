"""Exhaustive finite bridge from Dev148 to Dev147; not an NLP classifier."""
from collections import Counter
from itertools import product
import json
from finite_world_bridge_dev147 import classify

def diagnostics(n=6):
    if type(n) is not int or not 1<=n<=6:raise ValueError('bounded check')
    u=tuple(f'w{i}' for i in range(n));counts=Counter();invalid=Counter()
    for membership in product(range(3),repeat=n):
        # 0 absent from both, 1 prior-only, 2 present in both.
        old=tuple(x>0 for x in membership);new=tuple(x==2 for x in membership)
        for p in product((False,True),repeat=n):
            a=classify(u,list(zip(u,old,p)));b=classify(u,list(zip(u,new,p)))
            counts[(a,b)]+=1
            if a=='supported':assert b in ('supported','inconsistent')
            if a=='contradicted':assert b in ('contradicted','inconsistent')
            if a=='inconsistent':assert b=='inconsistent'
            if b=='unsupported':assert a=='unsupported'
            if b=='inconsistent':invalid[a]+=1
    assert sum(counts.values())==6**n
    return {'universe_size':n,'complete_refinement_pairs':6**n,'transition_counts':{f'{a}->{b}':v for (a,b),v in sorted(counts.items())},'invalid_after_refinement':dict(sorted(invalid.items())),'scope':'Same declared finite universe and same proposition, exact subset refinement only','historical_rubric_changed':False,'scientific_admission':False,'source_dispatch':False,'holdout_access':False}
if __name__=='__main__':print(json.dumps(diagnostics(),indent=2,sort_keys=True))
