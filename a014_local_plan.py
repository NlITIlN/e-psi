"""A014 source-bound transfer: actual dated BEA selected facts and preregistered numeric/scope checks."""
import secrets
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a014_bea_source_intake import verify,PATH as SOURCE_PATH,SUMMARY,ROOT,RAW_SHA,screen
from eval_exclusion_reference import digest,evaluate
BASE=Path(__file__).parent
STEM='v36_a014_bea_scope'
SOURCE_PIN='57c979c09db0387e06ecdd25f47f5b3dbe019378c6904d01c39f903a9a2c1556'
SOURCE_COMMIT='8a4e093cfb9fe9b0c2247856bf16bcb51b2a00e0'
MODELS={'1.7b':'qwen3-1.7b-q4km','8b':'qwen3-8b-q4km'}
TEMPLATE='a014_local_scope_generation_v1'
def path(s):return BASE/f'evidence/{STEM}_{s}_2026-12-23.json'
def cases():
    if sha(SOURCE_PATH.read_bytes())!=SOURCE_PIN:raise ValueError('source pin')
    verify()
    c={
      'revision':dict(question='What was the change from the second to the third displayed Q4 real GDP annualized estimate in percentage points? Give that change as a relative percentage of the second estimate, and say whether it establishes the exact unrounded revision.',slots=['displayed revision in percentage points','relative revision using second estimate','exact unrounded revision status']),
      'period':dict(question='Give the Q4 real GDP annualized rate and the reported nonannualized quarterly rate. Is the difference between the full-year 2.8% and the Q4 annualized rate evidence of a same-basis growth deceleration?',slots=['Q4 annualized real GDP rate','reported nonannualized Q4 rate','full-year versus Q4 basis distinction']),
      'average':dict(question='Calculate the simple average of the displayed Q4 real GDP and GDI growth rates. What average is reported in the supplied release, and do the displayed inputs establish the exact unrounded average?',slots=['evaluated simple displayed average','reported GDP/GDI average','exact unrounded average status']),
      'profit_change':dict(question='How much did the displayed quarterly change in profits from current production differ from Q3 to Q4, in billions? Can the difference be computed, and does it establish the Q4 profit level?',slots=['difference between signed profit changes, billion','explicit computability of displayed change difference','profit level status']),
      'price_gaps':dict(question='Compute the core-minus-headline PCE price-index growth gap for Q4 and the full year, in percentage points. Can either of these be treated as the exact unrounded gap?',slots=['Q4 core-minus-headline gap, pp','full-year core-minus-headline gap, pp','underlying exactness status']),
      'output_scope':dict(question='What Q4 real gross output growth is reported? What was real GDP growth? Does the supplied table let you derive either total by adding the industry value-added rates, and why?',slots=['reported real gross output growth','reported real GDP growth','aggregation/weight and distinct measure status']),
    }
    for v in c.values():v.update(root=ROOT,dossier=SUMMARY)
    k={
      'revision':['+0.1 percentage points','100/23 percent (about 4.35%)','no; displayed estimate revision not exact unrounded'],
      'period':['2.4% annualized','0.6% quarterly reported','no; annual-level comparison and annualized quarter are distinct'],
      'average':['3.45%','3.5% reported','no; rounded displayed rates do not establish exact unrounded average'],
      'profit_change':['219.7 billion increase in the change','yes from displayed signed changes','no; changes alone do not establish original level'],
      'price_gaps':['0.2 percentage points','0.3 percentage points','no; from rounded displayed rates only'],
      'output_scope':['1.7%','2.4% annualized','no; value-added rates require weights; gross output and value added/GDP are different measures'],
    }
    assert F('2.4')-F('2.3')==F('0.1')
    assert (F('2.4')-F('2.3'))/F('2.3')*100==F(100,23)
    assert (F('2.4')+F('4.5'))/2==F('3.45')
    assert F('204.7')-F('-15.0')==F('219.7')
    assert F('2.6')-F('2.4')==F('0.2') and F('2.8')-F('2.5')==F('0.3')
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
    p,k,m=[strict_json(path(s).read_bytes()) for s in ('plan','key','manifest')]
    c,expected=cases()
    if m!=manifest(p,k) or k!=expected or len(p)!=12 or len({r['dispatch_id'] for r in p})!=12 or {(r['model'],r['label']) for r in p}!={(m,q) for m in MODELS for q in c}:raise ValueError('plan')
    if any(r['payload']!=payload(r['model'],c[r['label']]) or r['root']!=ROOT for r in p):raise ValueError('payload binding')
    return p,k,m
def seen_build():
    p,k,m=load();hs=sorted({digest(r['payload']['messages'][0]['content']) for r in p})
    if len(hs)!=6:raise ValueError('prompt count')
    return dict(schema='methodology_seen_a014_prompt_delta_v1',source_intake_pin=SOURCE_PIN,plan_sha256=m['plan_sha256'],root=ROOT,normalized_prompt_sha256=hs,template=TEMPLATE,known_roots=49,known_components=48,scientific_acceptance=False,independence_claimed=False,model_training=False)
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
