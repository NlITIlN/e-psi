"""A017 local-only source-bound questions, prospective exact/unknown references."""
from fractions import Fraction as F
import random
from b_runner_dev01 import canonical,sha,strict_json
from a017_nfirs_source_candidate import BASE,PATH as SOURCE,ROOT,RAW_SHA,SUMMARY,verify
STEM='v36_a017_nfirs_local'
SOURCE_SHA='297a2d0cfc0aa4640947ca121292fd014501961c2eecdfec580f5fb838cf769f'
MODELS={'1.7b':'qwen3-1.7b-q4km','8b':'qwen3-8b-q4km'}
TEMPLATE='a017_local_report_scope_generation_v1'
def path(s):return BASE/f'evidence/{STEM}_{s}.json'
def cases():
    if sha(SOURCE.read_bytes())!=SOURCE_SHA:raise ValueError('source pin')
    verify()
    return {
     'counts':dict(question='How many fire departments contributed NFIRS records in 2025? Give the reported all-incident response volume and the fire-response volume, preserving how precise each value is.',
        slots=['2025 participating departments','all-type response count qualifier','fire-response count qualifier'],
        key=['21,366 participating fire departments','more than 30 million all-type responses','nearly 1.1 million fire responses']),
     'ratio_real':dict(question='What was the exact percentage of reported 2025 NFIRS responses that were fire responses? Is the reported percentage of annual fire incidents covered the same quantity?',
        slots=['exact response-share status','coverage percentage and denominator','distinction between response share and coverage'],
        key=['not established from rounded/bounded response figures','approximately 63% of annual fire incidents','not the same; denominators differ']),
     'ratio_toy':dict(question='For a hypothetical arithmetic check only, suppose the reported fire-response and all-response figures were exactly 1,100,000 and 30,000,000. Compute their ratio as a percentage. Does that establish the actual precise share?',
        slots=['hypothetical exact fraction or percent','hypothetical rounded percent','actual precise share status'],
        key=['11/300 as a fraction or 11/3 percent','about 3.67% under stated assumptions','no; assumptions are hypothetical']),
     'scope':dict(question='Does NFIRS contain a complete national census? Does 63% annual fire-incident coverage establish 63% of all types of responses? Can a precise national fire-response count be determined from the selected facts?',
        slots=['complete national census status','63% all-response coverage status','precise national fire-response count status'],
        key=['no; voluntary and incomplete','no; coverage concerns fire incidents','not established; response/incident scope and approximate inputs']),
     'coverage_toy':dict(question='Only in a toy calculation, assume 1,100,000 exactly observed fire incidents (one response per incident) is exactly 63% of all fire incidents. What is the implied total before rounding, and approximately how many incidents? Is this a verified NFIRS national estimate?',
        slots=['toy total exact rational','toy total nearest whole','verified real-estimate status'],
        key=['110000000/63 incidents','1,746,032 incidents rounded to nearest whole','no; explicit toy assumptions not verified by source']),
     'time':dict(question='In which year did NERIS launch and in which year was NFIRS discontinued? Is the reported 2025 NFIRS department count a verified count of 2026 NERIS departments?',
        slots=['NERIS launch year','NFIRS discontinued year','2026 NERIS department-count status'],
        key=['2025','2026','no; distinct system and reporting period'])
    }
def keys():
    return {i:x['key'] for i,x in cases().items()}
def prompt(x):
    return 'Use only the supplied selected factual summary and explicitly stated hypothetical assumptions. Do not browse or infer unstated facts. '+SUMMARY+' '+x['question']+' Answer in one to three concise sentences; distinguish observed source facts from conditional arithmetic and information not established.'
def make():
    rng=random.Random(170053);p=[]
    for tag,alias in MODELS.items():
        for label,x in cases().items():
            ident=sha(f'a017-local:{rng.getrandbits(256):064x}'.encode())[:32]
            p.append(dict(model=tag,label=label,root=ROOT,dispatch_id=ident,payload=dict(model=alias,messages=[dict(role='user',content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)))
    return p
def manifest(p,k):
    return dict(schema='v36_a017_local_only_v1',source_sha256=RAW_SHA,source_ledger_sha256=SOURCE_SHA,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,unique_slots_planned=36,scope='one new source family, method-development/evaluation only; local observation, not scientific admission',external_review_authorized=False,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False,requires_prior_full_composite_screen=True)
def verify_math():
    a=F(1100000,30000000);b=F(1100000)*100/63
    assert a==F(11,300) and a*100==F(11,3)
    assert b==F(110000000,63) and round(b)==1746032
    # Two distinct compatible hypothetical volumes demonstrate non-identification
    # even if approximation convention is unspecified; no actual bounds claimed.
    assert F(1090000,31000000)!=F(1099000,32000000)
    return True
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ('plan','key','manifest')]
    if (p,k,m)!=(make(),keys(),manifest(p,k)) or len(p)!=12 or len({x['dispatch_id'] for x in p})!=12:raise ValueError('frozen plan')
    verify_math();return p,k,m
if __name__=='__main__':
    p,k=make(),keys();m=manifest(p,k)
    for s,x in (('plan',p),('key',k),('manifest',m)):path(s).open('xb').write(canonical(x))
    load();print(m)

def seen_build():
    from a017_nfirs_source_candidate import block
    from eval_exclusion_reference import digest
    p,k,m=load();b=block();b['templates']=sorted(set(b['templates']+[TEMPLATE]));b['normalized_content_sha256']=sorted(set(b['normalized_content_sha256'])|{digest(x['payload']['messages'][0]['content']) for x in p})
    return dict(schema='v36_a017_seen_v1',source_sha256=RAW_SHA,source_ledger_sha256=SOURCE_SHA,plan_sha256=m['plan_sha256'],blocks=[b],scientific_acceptance=False,independence_claimed=False,model_training=False)
def screen_after(candidate):
    from c_blind_packet_seen_dev52 import screen
    from eval_exclusion_reference import evaluate
    d=strict_json(path('seen_delta').read_bytes())
    if d!=seen_build():raise ValueError('seen delta mismatch')
    old=screen(candidate);hit=set(evaluate(candidate,{'blocks':d['blocks']})['collisions'])
    if candidate.get('source_snapshot_sha256','').lower()==RAW_SHA:hit.add(ROOT)
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
