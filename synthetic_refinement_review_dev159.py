"""Parse all observed fictional reviewer branches, never choose provider preference."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib
from synthetic_refinement_review_dev158 import packet,canonical,sha
D=Path(__file__).resolve().parent
PINS={'evidence/v36_dev158_fictional_refinement_packet.json':'80492a7b7868858cc4e6034a4990bd23c5445a6cb7984fd399c0b3206c359d0f','evidence/v36_dev158_review_partial_rendered.json':'2957053fd6c27611725d1d2e0b4aad869132fe681fb1cb2c38c256039ff77158','evidence/v36_dev158_gemini_final_rendered.json':'b033248cd187db2ecc36a459488cfcbbc4578ab54526de85abff433407ee38ba'}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(p):
    b=(D/p).read_bytes();require(sha(b)==PINS[p],'pin '+p);return json.loads(b)
def parse(text,ids):
    lines=[x.strip() for x in text.splitlines() if x.strip() and x.strip()!='Thinking completed'];out={}
    for line in lines:
        x=json.loads(line);require(type(x) is dict and set(x)=={'id','label','rationale'} and x['id'] in ids and x['id'] not in out and x['label'] in ('S','C','U','I') and type(x['rationale']) is str and x['rationale'].strip(),'malformed/duplicate')
        out[x['id']]=x
    require(set(out)==ids,'incomplete roster');return out

def witnesses():
    # Separate snapshots from any-time union; explicit sets of record IDs.
    a,b,c=set(range(14)),set(range(14,31)),set(range(31,42));t=set(range(42,50));nested=[set(range(14)),set(range(17)),set(range(11))]
    require([len(x) for x in (a,b,c)]==[len(x) for x in nested]==[14,17,11],'snapshot counts')
    require(len(a|b|c)==42 and len(a|b|c|t)==50 and len(set.union(*nested))==17,'witnesses')
    # Half-up intervals: [66.15,66.25), [72.85,72.95); attainable difference open (6.6,6.8).
    l=F('72.85')-F('66.25');u=F('72.95')-F('66.15');require((l,u)==(F('6.6'),F('6.8')),'bounds')
    for x,y in [(F('66.2'),F('72.9')),(F('66.2'),F('72.86'))]:require(F('66.15')<=x<F('66.25') and F('72.85')<=y<F('72.95') and l<y-x<u,'rounding witness')
    return dict(snapshot_sizes=[14,17,11],disjoint_snapshot_union=42,transient_extra=8,period_union_witness=50,nested_period_union_witness=17,attainable_difference_interval={'lower':str(l),'upper':str(u),'both_open':True})

def report():
    p,dd,gg=[read(x) for x in PINS];require(p==packet(),'prompt/key replay')
    require(dd['prompt_sha256']==gg['prompt_sha256']==p['prompt_sha256'],'prompt binding')
    require(dd['qwen']['preference_selected'] is False and gg['response_ready'] is True,'provider state')
    key={x['id']:x['label'] for x in p['key']};ids=set(key)
    texts={'qwen_response_1':dd['qwen']['response1'],'qwen_response_2':dd['qwen']['response2'],'deepseek':dd['deepseek']['final'],'gemini_ai_studio':gg['final']}
    parsed={k:parse(v,ids) for k,v in texts.items()};summ={}
    for k,v in parsed.items():
        errors=[{'id':i,'expected':key[i],'observed':v[i]['label'],'rationale':v[i]['rationale']} for i in sorted(ids) if v[i]['label']!=key[i]]
        summ[k]=dict(qualified_labels=len(v),matching_labels=len(v)-len(errors),mismatches=errors)
    require([summ[k]['matching_labels'] for k in texts]==[17,18,18,18],'observed labels')
    require(summ['qwen_response_1']['mismatches'][0]['id']=='ea220ea922' and key['ea220ea922']=='U','period error binding')
    require('42' in parsed['qwen_response_1']['ea220ea922']['rationale'] and 'unbounded' in parsed['qwen_response_2']['ea220ea922']['rationale'],'actual rationales')
    require('[6.60,6.80]' in parsed['qwen_response_1']['0700994455']['rationale'],'interval wording')
    # Inclusive enclosure is true but weaker than exact open attainable interval; not a separate false label.
    w=witnesses();stable=[i for i in sorted(ids) if len({v[i]['label'] for v in parsed.values()})==1]
    return dict(schema='v36_dev159_fictional_refinement_review_v1',pins=PINS,prompt_sha256=p['prompt_sha256'],provider_count=3,rendered_response_branches=4,case_count=18,branch_results=summ,all_observed_branches_same_labels=len(stable),disputed_ids=sorted(ids-set(stable)),qwen_provider_branch_disagreement=True,qwen_preference_selected=False,aggregate_branch_accuracy_not_independent_metric=True,actual_rationale_observations={'period_scope':'Qwen response 1 conflates union of snapshots with every record present at any time. Response 2 and the other providers preserve transient possibility.','rounding_scope':'Qwen response 1 gives a closed enclosing interval; the exact attainable interval is open at both ends. This enclosure is valid as a weak bound, not evidence that the branch explicitly claims endpoints attainable.'},independent_witnesses=w,provider_urls={'qwen':dd['qwen']['url'],'deepseek':dd['deepseek']['url'],'gemini_ai_studio':gg['url']},scope='wholly fictional standalone classification, no source documents, private formula or independent scientific samples. Both Qwen branches retained without feedback/selection.',scientific_admission=False,legal_clearance=False,human_reference=False,source_dispatch=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
