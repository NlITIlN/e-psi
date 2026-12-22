"""Structural source-conflict candidate rubric, not a natural-language parser.
Scope: mathematical methodology evaluation only; no model training.
"""
from fractions import Fraction as F
def record(section,scope,value,unit,qualifier="estimated",supersedes=()):
    if not section or not scope or not unit or not qualifier:raise ValueError("incomplete record")
    if isinstance(value,float):raise TypeError("use exact numeric input")
    return dict(section=section,scope=scope,value=str(F(value)),unit=unit,qualifier=qualifier,supersedes=tuple(supersedes))
def validate(rows):
    by={}
    for r in rows:
        k=r["section"]
        if k in by:raise ValueError("duplicate section identity")
        by[k]=r
    for k,r in by.items():
        for old in r["supersedes"]:
            if old not in by or old==k:raise ValueError("invalid explicit revision reference")
            if (r["scope"],r["unit"])!=(by[old]["scope"],by[old]["unit"]):raise ValueError("cross-scope supersession")
    seen=set()
    def walk(k,active):
        if k in active:raise ValueError("revision cycle")
        if k not in seen:
            for a in by[k]["supersedes"]:walk(a,active|{k})
            seen.add(k)
    for k in by:walk(k,set())
    return by
def resolve(rows,scope,unit):
    by=validate(rows)
    relevant={k:r for k,r in by.items() if (r["scope"],r["unit"])==(scope,unit)}
    superseded={x for r in relevant.values() for x in r["supersedes"]}
    active={k:r for k,r in relevant.items() if k not in superseded}
    values=sorted({F(r["value"]) for r in active.values()})
    return dict(status="not_observed" if not values else "unique_documented" if len(values)==1 else "source_ambiguous",
                active_sections=sorted(active),values=[str(x) for x in values],superseded=sorted(superseded))
def literal(rows,section,scope,unit,value,complete=True,negated=False):
    """Claim about what the given section says, not the physical truth."""
    by=validate(rows);r=by.get(section)
    if r is None or (r["scope"],r["unit"])!=(scope,unit):
        return "S" if negated and complete else "C" if complete else "U"
    present=F(r["value"])==F(value)
    if not present and not complete:return "U"
    return ("C" if present else "S") if negated else ("S" if present else "C")
def current_documented(rows,scope,unit,value):
    r=resolve(rows,scope,unit)
    if r["status"]!="unique_documented":return "U"
    return "S" if F(r["values"][0])==F(value) else "C"
def solely_reports(rows,scope,unit,value,complete=True):
    """Strong closed-text claim of sole reported value. Historical values count."""
    if not complete:return "U"
    v={F(r["value"]) for r in validate(rows).values() if (r["scope"],r["unit"])==(scope,unit)}
    return "S" if v=={F(value)} else "C"
