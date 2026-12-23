"""Prospective cumulative screen. Preserve historical evaluators and union all known A011/A012 evidence."""
from a012_atomic_prereg import evaluate_current
from a011_seen_prompt_delta import evaluate_latest_a011


def evaluate_latest(candidate):
    rounds=(evaluate_current(candidate),evaluate_latest_a011(candidate))
    direct=set().union(*(set(x['direct_collisions']) for x in rounds))
    linked=set().union(*(set(x['linked_collisions']) for x in rounds))-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),
                linked_collisions=sorted(linked),independence_verified=False,admitted=False)
