"""Prospective §7 episode-card integrity, not a production route or historical schema."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod
from collections import Counter

def digest(s):
    if type(s) is not str:raise ValueError("source text must be Unicode")
    return sha256(s.encode("utf8")).hexdigest()

def validate_quote(span,sources):
    if type(span) is not dict or set(span)!={"source_id","sha256","start","end","quote"}:
        raise ValueError("quote schema")
    source=span["source_id"]
    if type(source) is not str or source not in sources:raise ValueError("source absent")
    s=sources[source]
    if digest(s)!=span["sha256"]:raise ValueError("source digest")
    a,b=span["start"],span["end"]
    if type(a) is not int or type(b) is not int or not 0<=a<b<=len(s):raise ValueError("codepoint offset")
    if type(span["quote"]) is not str or not span["quote"].strip() or s[a:b]!=span["quote"]:
        raise ValueError("quote mismatch")
    return True

def number(x):
    if type(x) is not str:raise ValueError("rational strings only")
    try:r=F(x)
    except (ValueError,ZeroDivisionError):raise ValueError("rational")
    if str(r)!=x:raise ValueError("canonical rational")
    return r

def validate_component(row):
    if type(row) is not dict or set(row)!={"state","value","interval","reason"}:raise ValueError("component schema")
    if type(row["reason"]) is not str or not row["reason"].strip():raise ValueError("reason required")
    st=row["state"];v=row["value"];interval=row["interval"]
    bounds=None
    if interval is not None:
        if type(interval) is not list or len(interval)!=2:raise ValueError("interval schema")
        bounds=tuple(number(x) for x in interval)
        if bounds[0]>bounds[1]:raise ValueError("interval order")
    if st=="observed":
        val=number(v)
        if bounds and not bounds[0]<=val<=bounds[1]:raise ValueError("point outside interval")
    elif st=="unknown":
        if v is not None:raise ValueError("unknown cannot carry point")
    elif st=="undefined":
        if v is not None or interval is not None:raise ValueError("undefined cannot carry point or interval")
    else:raise ValueError("state")
    return True

def validate_card(card,sources,planned):
    if type(card) is not dict or set(card)!={"schema_version","scope","quotes","basis","alternative","next_check","components","replay","route"}:
        raise ValueError("card schema")
    if card["schema_version"]!="3.5-prospective-reference" or card["scope"]!="method-development/evaluation" or card["route"]!="research_only":
        raise ValueError("scope/version/route")
    for field in ("basis","alternative","next_check","replay"):
        if type(card[field]) is not str or not card[field].strip():raise ValueError(field)
    if type(card["quotes"]) is not list:raise ValueError("quote list")
    for span in card["quotes"]:validate_quote(span,sources)
    if type(card["components"]) is not dict or set(card["components"])!=set(planned):raise ValueError("planned roster")
    for row in card["components"].values():validate_component(row)
    if any(row["state"]=="observed" for row in card["components"].values()) and not card["quotes"]:
        raise ValueError("observed assertion requires evidence")
    return True

def noisy_or(ps):
    ps=tuple(ps)
    if not ps or any(type(p) is not F or not 0<=p<=1 for p in ps):raise ValueError("nonempty exact probabilities")
    return 1-prod((1-p for p in ps),start=F(1))

def union_bounds(ps):
    ps=tuple(ps);noisy_or(ps)
    return max(ps),min(F(1),sum(ps))

def checks():
    # Exhaustive finite joint samples: fixed event marginals never justify
    # multiplying complements unless independence is separately established.
    checked=0;by= {}
    for n in (2,3):
        atoms=tuple(product((0,1),repeat=n))
        for outcomes in product(atoms,repeat=4):
            ps=tuple(F(sum(x[j] for x in outcomes),4) for j in range(n))
            observed=F(sum(any(x) for x in outcomes),4)
            lo,hi=union_bounds(ps)
            assert lo<=observed<=hi
            checked+=1
            by.setdefault(ps,set()).add(observed)
    for ps,s in by.items():
        assert (min(s),max(s))==union_bounds(ps)
    p=F(3,5)
    return dict(joint_rosters=checked,marginal_vectors=len(by),
        duplicated_same_event=str(p),independent_two_events=str(noisy_or((p,p))),
        arbitrary_joint_bounds=list(map(str,union_bounds((p,p)))),
        noisy_or_route="retrospective_diagnostic_only",logistic_candidate_fitted=False,scientific_acceptance=False)
