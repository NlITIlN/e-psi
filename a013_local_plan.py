"""A013 fixed source-bound local transfer; author keys and dispatch frozen before inference."""
import secrets
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a013_bts_source_intake import verify,PATH as SOURCE_PATH,SUMMARY,ROOT,RAW_SHA,screen
from eval_exclusion_reference import digest,evaluate
BASE=Path(__file__).parent
STEM='v36_a013_bts_scope'
SOURCE_PIN='f87014efc2a72715d337028a47de339cde46217ec54e18260090d87dab2a3d50'
SOURCE_COMMIT='b0402e24ae4be69b434e8be8aeafb3e2ddb26697'
MODELS={'1.7b':'qwen3-1.7b-q4km','8b':'qwen3-8b-q4km'}
TEMPLATE='a013_local_scope_generation_v1'
def path(s):return BASE/f'evidence/{STEM}_{s}_2026-12-23.json'
def cases():
    if sha(SOURCE_PATH.read_bytes())!=SOURCE_PIN:raise ValueError('source pin')
    verify()
    c={
      'broad_forecast':dict(question='Subtract the displayed December observed total from the broader 95.8-million preliminary forecast. Is this difference numerically computable, and does it establish a same-scope forecast error?',slots=['evaluated displayed difference, million','explicit computability of displayed difference','same-scope forecast error status and reason']),
      'narrow_forecast':dict(question='Give the displayed difference between the U.S. scheduled-service preliminary forecast and later observed total. Can that difference be calculated from the supplied numbers, and is it the exact unrounded forecast error?',slots=['evaluated displayed difference, million','explicit computability of displayed difference','exact unrounded error status']),
      'seasonal_month':dict(question='Calculate the percentage increase using the displayed unadjusted November and December 2024 systemwide totals. Compare it to the reported seasonally adjusted monthly change. Are the two series interchangeable because the displayed December totals coincide?',slots=['evaluated percentage increase unadjusted displayed values','reported seasonally adjusted monthly percent','interchangeability status with reason']),
      'year_over_year':dict(question='What are the reported year-over-year December changes for the unadjusted and seasonally adjusted series? Does the arithmetic using the displayed unadjusted values establish the exact unrounded change?',slots=['reported unadjusted December annual percent','reported seasonally adjusted December annual percent','exact unrounded change established or not']),
      'international_share':dict(question='Calculate the international share using the displayed unadjusted December international and systemwide quantities. What would it be using the displayed seasonally adjusted quantities? Are these exact unrounded shares?',slots=['evaluated unadjusted share percentage','evaluated seasonally adjusted share percentage','exact unrounded shares status']),
      'accuracy_formula':dict(question='Using the displayed narrower preliminary forecast and later observed total, compute absolute displayed difference divided by the observed total as a percentage. Does the supplied information establish the exact formula BTS used for its published accuracy statement? What accuracy did BTS report?',slots=['evaluated displayed relative error, observed denominator','whether actual BTS accuracy formula established','reported narrower forecast accuracy statement']),
    }
    for r in c.values():r.update(root=ROOT,dossier=SUMMARY)
    k={
      'broad_forecast':['12.5 million','yes, arithmetic from displayed values only','no; broader preliminary forecast includes all carriers and unscheduled service, observed narrower U.S. scheduled service'],
      'narrow_forecast':['1.2 million','yes, displayed arithmetic','no exact unrounded error; finite displayed precision'],
      'seasonal_month':['6200/771 percent, approximately 8.04%','+0.2% reported','no; adjustment changes the series and comparison rates'],
      'year_over_year':['+5.9% reported','+2.3% reported','no; rounded display not exact underlying change'],
      'international_share':['11240/833 percent, approximately 13.49%','11290/833 percent, approximately 13.55%','no; shares from displayed amounts only'],
      'accuracy_formula':['1200/833 percent, approximately 1.44%','no exact BTS formula supplied; specified calculation not necessarily official formula','over 98% accurate (reported, not exactly 98%)'],
    }
    assert F('95.8')-F('83.3')==F('12.5') and F('84.5')-F('83.3')==F('1.2')
    assert (F('83.3')-F('77.1'))/F('77.1')*100==F(6200,771)
    assert F('11.24')/F('83.3')*100==F(11240,833) and F('11.29')/F('83.3')*100==F(11290,833)
    assert (F('84.5')-F('83.3'))/F('83.3')*100==F(1200,833)
    assert sum(len(v['slots']) for v in c.values())==18
    return c,k

def prompt(c):
    return 'Use only this supplied selected fact summary and arithmetic from the stated assumptions. Do not browse or infer unstated facts. '+c['dossier']+' '+c['question']+' Give a concise answer in one to three sentences; if requested information is absent, say it is not established by the provided text.'
def manifest(p,k):
    return dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,source_snapshot_sha256=RAW_SHA,source_ledger_sha256=SOURCE_PIN,source_intake_commit=SOURCE_COMMIT,unique_slots_planned=36,provider_votes_planned=108,quote_contract='standalone_sufficient_exact_span',model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
def payload(m,c):
    return dict(model=MODELS[m],messages=[dict(role='user',content=prompt(c))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)
def create():
    c,k=cases();p=[dict(model=m,label=label,root=ROOT,dispatch_id=secrets.token_hex(16),payload=payload(m,x)) for m in MODELS for label,x in c.items()]
    return p,k,manifest(p,k)
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ('plan','key','manifest')];c,expected=cases()
    if m!=manifest(p,k) or k!=expected or len(p)!=12 or len({r['dispatch_id'] for r in p})!=12 or {(r['model'],r['label']) for r in p}!={(m,q) for m in MODELS for q in c}:raise ValueError('plan')
    if any(r['payload']!=payload(r['model'],c[r['label']]) or r['root']!=ROOT for r in p):raise ValueError('payload binding')
    return p,k,m

def seen_build():
    p,k,m=load();hs=sorted({digest(r['payload']['messages'][0]['content']) for r in p})
    if len(hs)!=6:raise ValueError('prompt count')
    return dict(schema='methodology_seen_a013_prompt_delta_v1',source_intake_pin=SOURCE_PIN,plan_sha256=m['plan_sha256'],root=ROOT,normalized_prompt_sha256=hs,template=TEMPLATE,known_roots=48,known_components=47,scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen_verify():
    d=strict_json(path('seen_prompt_delta').read_bytes())
    if d!=seen_build():raise ValueError('prompt delta mismatch')
    return d

def screen_latest(candidate):
    r=screen(candidate);d=seen_verify();b=dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=d['normalized_prompt_sha256'],templates=[TEMPLATE]);hits=evaluate(candidate,{'blocks':[b]})['collisions']
    direct=set(r['direct_collisions'])|set(hits);linked=set(r['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k,m=create()
    for s,x in (('plan',p),('key',k),('manifest',m)):path(s).open('xb').write(canonical(x))
    path('seen_prompt_delta').open('xb').write(canonical(seen_build()));load();seen_verify();print(m)
