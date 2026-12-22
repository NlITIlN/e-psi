"""Prospective annotation guardrails. Not an automatic semantic annotator."""
from typing import Optional

def qualifier_scope(required: bool, in_scope_assertion: Optional[bool], qualifier: str) -> str:
    """Inputs come from a semantic annotator, not lexical heuristics.
    A target assertion need not provide a number. Off-scope markers never fill a slot.
    """
    if type(required) is not bool or (in_scope_assertion is not None and type(in_scope_assertion) is not bool):
        raise ValueError("invalid scope state")
    if qualifier not in {"preserved", "omitted", "contradicted", "unclear"}:
        raise ValueError("invalid qualifier observation")
    if not required or in_scope_assertion is False:
        return "not_applicable"
    if in_scope_assertion is None:
        return "unclear"
    return qualifier

def exact_span_status(text: str, span: str, start: Optional[int]=None, end: Optional[int]=None) -> str:
    """Separate semantic evidence from exact source traceability.
    Offsets, when supplied, are Unicode code-point offsets in the original text.
    """
    if not isinstance(text,str) or not isinstance(span,str) or not span:
        raise ValueError("invalid text or empty span")
    if (start is None) != (end is None):
        raise ValueError("incomplete offsets")
    if start is not None:
        if type(start) is not int or type(end) is not int or not (0<=start<end<=len(text)):
            raise ValueError("invalid offsets")
        return "exact" if text[start:end]==span else "mismatch"
    pos=text.find(span)
    if pos<0:
        return "mismatch"
    if text.find(span,pos+1)>=0:
        return "ambiguous_location"
    return "exact"

