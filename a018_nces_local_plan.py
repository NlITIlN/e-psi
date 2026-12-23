"""A018 separately frozen local-only NCES scope/denominator and toy arithmetic plan."""
from fractions import Fraction as F
import random
from b_runner_dev01 import canonical,sha,strict_json
from a018_nces_source_candidate import BASE,PATH as SOURCE,ROOT,RAW_SHA,SUMMARY,verify
STEM='v36_a018_nces_local'
SOURCE_SHA='4e3ed98cce0de1a2d5014918880fb555756cf95ed266e28a5b3dc899e00015c3'
MODELS={'1.7b':'qwen3-1.7b-q4km','8b':'qwen3-8b-q4km'}
TEMPLATE='a018_local_cohort_measure_generation_v1'
CASES={'cohort_definition': {'question': 'What does the four-year public ACGR measure? Name the starting cohort, the time horizon, and both qualifying diploma types, including the condition for the alternate diploma.', 'slots': ['first-time ninth graders adjusted cohort', 'within four years', 'regular diploma', 'state-defined alternate diploma for most significant cognitive disabilities']}, 'displayed_change': {'question': 'What were the two displayed ACGR percentages and school years? Treat these displayed percentages as numbers for arithmetic only: give their difference in percentage points AND the relative increase compared with the earlier displayed rate, to two decimal places. Is the exact unrounded relative change identified?', 'slots': ['80% in 2011–12', '87% in 2021–22', '7 percentage points', '8.75% relative increase', 'unrounded change not identified from supplied rounded/whole figures']}, 'imputation': {'question': 'Does the 2021–22 national rate cover all 50 states and DC? Which two states are imputed because state data were unavailable? Does the national statistic verify an observed state-specific rate for either state?', 'slots': ['50 states and DC', 'New Mexico', 'Oklahoma', 'no observed state-specific rate established']}, 'private_measure': {'question': 'What was the reported private-school statistic, giving its cohort and reporting year? Was it an ACGR? Does the reported 87% versus about 96% establish a nine-percentage-point gap in like-for-like four-year graduation rates?', 'slots': ['fall 2020 private-school 12th graders', 'about 96% graduated 2020–21', 'not ACGR; not based on adjusted first-time grade-9 cohort', 'no like-for-like gap; different cohort/period']}, 'unidentified_count': {'question': 'Can you determine the exact count of US public-school students graduating via ACGR in 2021–22 from the supplied summary? If not, explain what number would be needed and why the displayed rate is insufficient for an exact count.', 'slots': ['not identified', 'adjusted cohort denominator absent', 'unrounded rate or direct numerator needed for exact count']}, 'toy_adjustment': {'question': 'For a purely hypothetical cohort, initial first-time ninth-grade enrollment is exactly 1000. There are 60 incoming transfers, 10 immigrants joining, 30 outgoing transfers, 5 emigrants and 5 deaths; categories are disjoint. Exactly 900 qualify as within-four-year graduates. Calculate the adjusted denominator, write the exact reduced fraction for ACGR (not just a decimal), give the percentage rounded to two decimal places, and state whether it is an actual NCES estimate.', 'slots': ['1030', '90/103', '87.38%', 'hypothetical not actual NCES estimate']}}
def path(s):return BASE/f'evidence/{STEM}_{s}.json'
def cases():
    if sha(SOURCE.read_bytes())!=SOURCE_SHA:raise ValueError('source pin')
    verify()
    import copy
    return copy.deepcopy(CASES)
def keys():return {i:x['slots'] for i,x in cases().items()}
def prompt(x):return 'Use only the supplied selected factual summary and explicitly stated hypothetical assumptions. Do not browse or infer unstated facts. '+SUMMARY+' '+x['question']+' Answer in one to three concise sentences; distinguish observed source facts from conditional arithmetic and information not established.'
def make():
    rng=random.Random(180057);p=[]
    for tag,alias in MODELS.items():
        for label,x in cases().items():
            ident=sha(f'a018-local:{rng.getrandbits(256):064x}'.encode())[:32]
            p.append(dict(model=tag,label=label,root=ROOT,dispatch_id=ident,payload=dict(model=alias,messages=[dict(role='user',content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)))
    return p
def manifest(p,k):return dict(schema='v36_a018_local_only_v1',source_sha256=RAW_SHA,source_ledger_sha256=SOURCE_SHA,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,unique_slots_planned=48,scope='one linked source family, method-development/evaluation only; local observation, not scientific admission',external_review_authorized=False,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False,requires_prior_full_composite_screen=True)
def verify_math():
    n=1000+60+10-30-5-5
    assert n==1030 and F(900,n)==F(90,103) and round(100*F(900,n),2)==F('87.38')
    assert 87-80==7 and F(87-80,80)*100==F('8.75')
    # Distinct unrounded rates may round to the same shown figures; no exact unrounded rate claim.
    assert round(F('86.8'))==round(F('87.1'))==87 and round(F('79.8'))==round(F('80.1'))==80
    assert F('86.8')/F('80.1')!=F('87.1')/F('79.8')
    return True
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ('plan','key','manifest')]
    if (p,k,m)!=(make(),keys(),manifest(p,k)) or len(p)!=12 or len({x['dispatch_id'] for x in p})!=12:raise ValueError('frozen plan')
    verify_math();return p,k,m
def seen_build():
    from a018_nces_source_candidate import block
    from eval_exclusion_reference import digest
    p,k,m=load();b=block();b['templates']=sorted(set(b['templates']+[TEMPLATE]));b['normalized_content_sha256']=sorted(set(b['normalized_content_sha256'])|{digest(x['payload']['messages'][0]['content']) for x in p})
    return dict(schema='v36_a018_seen_v1',source_sha256=RAW_SHA,source_ledger_sha256=SOURCE_SHA,plan_sha256=m['plan_sha256'],blocks=[b],scientific_acceptance=False,independence_claimed=False,model_training=False)
def screen_after(candidate):
    from c_blind_packet_containment_dev56 import screen
    from eval_exclusion_reference import evaluate
    d=strict_json(path('seen_delta').read_bytes())
    if d!=seen_build():raise ValueError('seen delta mismatch')
    old=screen(candidate);hit=set(evaluate(candidate,{'blocks':d['blocks']})['collisions'])
    if candidate.get('source_snapshot_sha256','').lower()==RAW_SHA:hit.add(ROOT)
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k=make(),keys();m=manifest(p,k)
    for s,x in (('plan',p),('key',k),('manifest',m)):path(s).open('xb').write(canonical(x))
    load();d=seen_build();path('seen_delta').open('xb').write(canonical(d));print(m,sha(path('seen_delta').read_bytes()))
