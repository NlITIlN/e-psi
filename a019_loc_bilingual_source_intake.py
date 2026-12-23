"""A019 LOC bilingual source-only candidate; no model dispatch or scientific admission."""
import hashlib,html,re,json
from pathlib import Path
from fractions import Fraction as F
from b_runner_dev01 import sha,strict_json
BASE=Path(__file__).parent
SOURCE=BASE/'evidence/v36_a019_loc_bilingual_source_draft.json'
SCREEN=BASE/'evidence/v36_a019_loc_bilingual_prior_screen.json'
SOURCE_PIN='013bbdf46522151d58a326a195e3b50cd2a9e8686b1be94da42573adf2d1476b'
SCREEN_PIN='70d390991e82c05a66196ed5e5f4ca86552e17d7d1541f32d11f62a91caa2f70'
A018_DELTA_PIN='c9439acee77397b239d90d2eaec415f8dacbf8b5db839b6459ec4c7f3d19957d'
ROOT='loc_fy2023_general_information_bilingual'
URLS=('https://www.loc.gov/about/general-information/','https://www.loc.gov/about/informacion-general/')
ANCHORS={'en':('more than 24.5 million','more than 178.2 million','more than 441,500','more than 25.77 million','more than 15.99 million','more than 138.5 million'),
'es':('casi 24,5 millones','Agregó un total de 178,2 millones','más de 978,900 títulos')}
NO_ADMISSION=dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_receipts():
    from a018_nces_local_plan import path as a018_path
    raw=SOURCE.read_bytes();observed=SCREEN.read_bytes()
    require(sha(raw)==SOURCE_PIN and sha(observed)==SCREEN_PIN,'source or screen pin')
    d=strict_json(raw);s=strict_json(observed)
    require(d['root']==ROOT and d['family_count']==1,'one related source family')
    require(tuple(x['url'] for x in d['sources'])==URLS and [x['lang'] for x in d['sources']]==['en','es'],'edition identity')
    require(all(d[k] is False for k in ('scientific_admission','scientific_acceptance','human_gold','model_training','model_dispatch')),'source scope')
    require(s['source_draft_sha256']==SOURCE_PIN and s['a018_delta_sha256']==A018_DELTA_PIN==sha(a018_path('seen_delta').read_bytes()),'source or A018 binding')
    c=s['candidate'];require(c['root']==ROOT and c['source_urls']==list(URLS) and c['source_text']==d['summary'] and c['source_snapshot_sha256']==d['sources'][0]['sha256'],'candidate binding')
    require(s['b75_exact_prior']==NO_ADMISSION and s['combined']==NO_ADMISSION and s['a018_matches']=={},'actual prior result')
    require(s['prior_artifacts_unchanged'] is True and s['known_coverage_only'] is True and s['elapsed_seconds']>0,'prior coverage scope')
    require(all(s[k] is False for k in ('scientific_acceptance','model_training','model_dispatch')),'screen scope')
    return d,s
def verify_original_bytes(data,record):
    require(len(data)==record['bytes'] and sha(data)==record['sha256'],'raw HTML identity')
    text=html.unescape(re.sub('<[^>]+>',' ',data.decode('utf-8')))
    text=re.sub(r'\s+',' ',text)
    require(all(a in text for a in (*record['anchors'],*ANCHORS[record['lang']])),'public anchor mismatch')
    return True
def verify_local_originals(root=BASE.parent):
    d,_=verify_receipts()
    for r in d['sources']:verify_original_bytes((root/r['file']).read_bytes(),r)
    return True
def lower_bound_witness():
    lower=sum(map(F,('25.77','15.99','138.5')))
    # Even disjoint hypothetical categories each strictly above the displayed floors
    # can coexist with the stated total lower bound, without any conclusion about actual figures.
    categories=(F('26'),F('16'),F('139'))
    total=sum(categories)
    require(lower==F('180.26') and all(x>y for x,y in zip(categories,map(F,('25.77','15.99','138.5')))),'displayed arithmetic')
    require(total==181 and total>F('178.2'),'compatible counterexample')
    return lower,total
if __name__=='__main__':
    verify_receipts();verify_local_originals();print('Actual source bytes and archived screen receipt verified; lower bound witness',lower_bound_witness())
