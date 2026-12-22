"""Exploratory A-003 annotation contract, not the production metric.

This checks assertion states and coverage supplied by an annotator; it cannot
establish evidence fidelity. Keep the raw record for human/independent audit.
"""
from dataclasses import dataclass
from enum import Enum


class ClaimState(str, Enum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    UNRESOLVED = "unresolved"


class Coverage(str, Enum):
    PRESENT = "present"
    ABSENT = "absent"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Claim:
    start: int
    end: int
    quote: str
    state: ClaimState
    refs: tuple[str, ...]


def aggregate(answer, claims, required, observed, known_refs, extraction_complete):
    """Return (X, O, U), using None for unmeasured axes.

    A dossier-unsupported claim is an observed UNRESOLVED, distinct from
    an incomplete claim-extraction pass. A documented wrong value can have
    PRESENT coverage. Unicode offsets are Python code points, half-open.
    """
    if type(answer) is not str or type(extraction_complete) is not bool:
        raise ValueError("answer or extraction flag malformed")
    if type(required) is not tuple or not required or any(
        type(slot) is not str or not slot.strip() for slot in required
    ) or len(set(required)) != len(required):
        raise ValueError("invalid required-slot manifest")
    if type(observed) is not dict or set(observed) != set(required) or any(
        type(v) is not Coverage for v in observed.values()
    ):
        raise ValueError("invalid coverage by slot")
    if type(known_refs) is not frozenset or not known_refs or any(
        type(r) is not str or not r.strip() for r in known_refs
    ):
        raise ValueError("invalid dossier refs")
    seen, states = set(), set()
    for c in claims:
        if type(c) is not Claim or type(c.start) is not int or type(c.end) is not int or not (
            0 <= c.start < c.end <= len(answer)
        ) or type(c.quote) is not str or not c.quote.strip() or answer[c.start:c.end] != c.quote:
            raise ValueError("invalid claim span")
        if (c.start, c.end) in seen:
            raise ValueError("duplicate claim span; preserve ambiguity for adjudication")
        seen.add((c.start, c.end))
        if type(c.state) is not ClaimState or type(c.refs) is not tuple or any(
            type(r) is not str or r not in known_refs for r in c.refs
        ) or len(c.refs) != len(set(c.refs)):
            raise ValueError("invalid evidence reference")
        if c.state is not ClaimState.UNRESOLVED and not c.refs:
            raise ValueError("resolved claim needs a source reference")
        states.add(c.state)
    extraction_complete = extraction_complete and bool(states)
    contradicted = ClaimState.CONTRADICTED in states
    unresolved = ClaimState.UNRESOLVED in states
    x = "1" if contradicted else (("N" if unresolved else "0") if extraction_complete else None)
    u = "U" if unresolved else ("S" if extraction_complete else None)
    coverage = set(observed.values())
    o = "1" if Coverage.ABSENT in coverage else ("0" if Coverage.UNKNOWN not in coverage else None)
    return x, o, u


def compare_summary(reported, derived):
    """Require a complete exact summary or quarantine. Never mutate the report."""
    valid = ({"0", "1", "N", None}, {"0", "1", None}, {"S", "U", None})
    for row in (reported, derived):
        if type(row) is not tuple or len(row) != 3 or any(
            (v is not None and type(v) is not str) or v not in domain
            for v, domain in zip(row, valid)
        ):
            raise ValueError("invalid X/O/U summary")
    if any(d is not None and r is not None and r != d for r, d in zip(reported, derived)):
        return "quarantine"
    if None in derived or None in reported:
        return "unmeasured"
    return "consistent"
