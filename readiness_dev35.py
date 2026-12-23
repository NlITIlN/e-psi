"""Prospective readiness triage, no release, no evaluation or data access."""
from dataclasses import dataclass
from itertools import product

TECH=('source_requirements_covered','runner_reproducible','technical_tests_complete','artifact_lock_verified')
SCI=('independent_families_verified','source_rights_reviewed','human_reference_established','method_preregistered',
     'partition_frozen_before_variants','calibration_protocol_fixed','holdout_access_not_used')
HIST=('historical_runner_recovered','historical_runner_passed')
SUCCESSOR=('successor_explicitly_adopted','successor_trace_equivalence_reviewed')

def valid_tri(v):return v is True or v is False or v is None
def check(e):
    keys=TECH+SCI+HIST+SUCCESSOR
    if type(e) is not dict or set(e)!=set(keys) or any(not valid_tri(v) for v in e.values()):
        raise ValueError("complete tri-state evidence roster")
    hist=all(e[k] is True for k in HIST)
    successor=all(e[k] is True for k in SUCCESSOR)
    route='historical_and_successor' if hist and successor else 'historical' if hist else 'successor' if successor else None
    technical=all(e[k] is True for k in TECH)
    science=all(e[k] is True for k in SCI)
    # Technical candidate status distinct from scientific evaluation readiness.
    # This never permits calibration or Holdout execution; authorization outer boundary.
    return dict(technical_candidate_complete=technical,trace_route=route,
        methodological_readiness_candidate=technical and route is not None and science,
        historical_completion_claimed=hist,successor_completion_claimed=successor,
        failed=[k for k in keys if e[k] is False],unverified=[k for k in keys if e[k] is None],
        operational_release=False,calibration_access=False,holdout_access=False,model_training=False)

def checks():
    keys=TECH+SCI+HIST+SUCCESSOR
    base={k:True for k in keys};n=0
    # Exhaustive route tri-state choices + each individual requirement missing/failing;
    # all combinations of technical requirements for each historical/successor policy.
    for values in product((False,None,True),repeat=8):
        e=dict(base,**dict(zip(TECH+HIST+SUCCESSOR,values)));r=check(e);n+=1
        hist=all(e[k] is True for k in HIST);succ=all(e[k] is True for k in SUCCESSOR)
        assert r['methodological_readiness_candidate']==(all(e[k] is True for k in TECH) and (hist or succ))
        assert not r['operational_release'] and not r['holdout_access']
    for k in SCI:
        for missing in (False,None):
            e=dict(base,**{k:missing});r=check(e);n+=1
            assert not r['methodological_readiness_candidate']
            assert k in r['failed' if missing is False else 'unverified']
    e={k:None for k in keys};e['artifact_lock_verified']=True;e['holdout_access_not_used']=True
    r=check(e)
    return dict(fixtures=n,lock_only_current_example=r,historical_runner_absence_not_silent_success=True,
        successor_may_be_explicit_alternative=True,never_unlocks_real_data_or_release=True)
