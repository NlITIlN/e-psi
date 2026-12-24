"""Finite fictional diagnostics only: explicit enumerations, not unrestricted NLP entailment."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
D=Path(__file__).resolve().parent
STATUSES=('supported','contradicted','unsupported','inconsistent','incomplete')
def classify(universe, rows):
    """Universe is an explicit finite scope. Each evaluated row is (id, admissible, proposition).
    An unevaluated universe member is not evidence that it is inadmissible.
    Caller must justify that the declared universe itself is exhaustive for the fictional task.
    """
    if type(universe) not in (tuple,list) or any(type(x) is not str or not x for x in universe) or len(set(universe))!=len(universe):
        raise ValueError('invalid universe')
    if type(rows) not in (tuple,list):raise ValueError('invalid rows')
    seen={}
    for row in rows:
        if type(row) not in (tuple,list) or len(row)!=3:raise ValueError('invalid row')
        k,a,p=row
        if type(k) is not str or k not in universe or k in seen or type(a) is not bool or type(p) is not bool:raise ValueError('invalid binding or truth value')
        seen[k]=(a,p)
    if len(seen)!=len(universe):return 'incomplete'
    truth={p for a,p in seen.values() if a}
    return {frozenset():'inconsistent',frozenset({True}):'supported',frozenset({False}):'contradicted',frozenset({True,False}):'unsupported'}[frozenset(truth)]
def exhaustive(n=6):
    if type(n) is not int or not 0<=n<=8:raise ValueError('diagnostic limit')
    universe=tuple(f'w{i}' for i in range(n));counts=Counter()
    for a in product((False,True),repeat=n):
        for p in product((False,True),repeat=n):
            rows=tuple(zip(universe,a,p));status=classify(universe,rows)
            # Independently express universal/existential truth conditions.
            mask=[i for i in range(n) if a[i]]
            oracle='inconsistent' if not mask else ('supported' if all(p[i] for i in mask) else ('contradicted' if all(not p[i] for i in mask) else 'unsupported'))
            assert status==oracle
            counts[status]+=1
            if n:assert classify(universe,rows[:-1])=='incomplete'
    expected={'inconsistent':2**n,'supported':3**n-2**n,'contradicted':3**n-2**n,'unsupported':4**n-2*3**n+2**n}
    assert all(counts[k]==v for k,v in expected.items())
    return {'universe_size':n,'complete_cases':4**n,'incomplete_cases':4**n if n else 0,'complete_status_counts':expected,'scope':'fully enumerated fictional finite universe only','scientific_admission':False,'source_dispatch':False,'holdout_access':False,'historical_A_rubric_changed':False}
if __name__=='__main__':print(json.dumps(exhaustive(),sort_keys=True,indent=2))
