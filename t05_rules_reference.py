"""New finite Boolean reference contract, not the historical T05 implementation."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product


@dataclass(frozen=True)
class Finding:
    status: str
    conflict: int | None
    supports: dict | None = None
    violates: dict | None = None


def inspect_rule(variables, premises, obligation, *, budget=4096):
    """Premises/obligation are CNFs; a literal is an optionally negated name.

    Only a forced violation is a conflict. Underdetermination and impossible
    premises stay distinct and neither is scored as compliance or breach.
    """
    names = tuple(variables)
    if any(not isinstance(n,str) or not n.isidentifier() for n in names):
        raise ValueError("invalid variable")
    if len(set(names)) != len(names) or type(budget) is not int or budget < 1:
        raise ValueError("invalid variable list or budget")
    clauses = tuple(tuple(tuple(c) for c in cnf) for cnf in (premises,obligation))
    for cnf in clauses:
        for clause in cnf:
            for literal in clause:
                if not isinstance(literal,str) or literal.removeprefix('!') not in names:
                    raise ValueError("undeclared or invalid literal")
    def holds(cnf,state):
        return all(any(not state[x[1:]] if x.startswith('!') else state[x]
                       for x in clause) for clause in cnf)
    if 2**len(names) > budget:
        return Finding("budget_exceeded",None)
    yes = no = None
    for vals in product((False,True),repeat=len(names)):
        state = dict(zip(names,vals))
        if holds(clauses[0],state):
            if holds(clauses[1],state):
                yes = state if yes is None else yes
            else:
                no = state if no is None else no
            if yes is not None and no is not None:
                return Finding("underdetermined",None,yes,no)
    if yes is not None:
        return Finding("entailed",0,yes)
    if no is not None:
        return Finding("contradicted",1,None,no)
    return Finding("impossible_premises",None)


def summarize(rows):
    """Rows: unique id, positive rational weight, critical flag, finding.

    The known-only rate is reported with weighted coverage and all critical
    forced conflicts; it must not be interpreted as a full-domain rate.
    """
    known = conflict = total = Fraction(0)
    critical = []
    statuses = {}
    seen = set()
    for key, weight, is_critical, result in rows:
        weight = Fraction(weight)
        if not isinstance(key,str) or not key or key in seen or weight <= 0 or type(is_critical) is not bool:
            raise ValueError("invalid or duplicate rule row")
        seen.add(key)
        total += weight
        statuses[result.status] = statuses.get(result.status,0)+1
        if result.conflict is not None:
            known += weight
            conflict += weight*result.conflict
            if is_critical and result.conflict:
                critical.append(key)
    return dict(known_rate=conflict/known if known else None,
                known_weight=known, total_weight=total,
                coverage=known/total if total else None,
                status_counts=statuses, critical_conflicts=tuple(critical))
