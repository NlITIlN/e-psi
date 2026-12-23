"""Dev75: append-only 14B extension of Dev74; exact same questions and threshold."""
from copy import deepcopy
import b_minimum_gate_dev74_plan as parent
from b_runner_dev01 import BASE,canonical,sha,strict_json
STEM='v36_b_minimum_gate_14b_dev75'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
ROOT=parent.ROOT;TEMPLATE=parent.TEMPLATE;GRAMMAR=parent.GRAMMAR;DOMAINS=parent.DOMAINS
POLICY=deepcopy(parent.POLICY);GUARDS=deepcopy(parent.GUARDS);RUNTIME=deepcopy(parent.RUNTIME)
ARTIFACTS={'14b':dict(filename='Qwen3-14B-Q4_K_M.gguf',alias='qwen3-14b-q4km',sha256='5ff1fe7a07aebc8d090682d01b17cf268a1b4680c6477050ce75a600aecb9efb',bytes=9001753376,parameters_b='14',source='https://huggingface.co/ggml-org/Qwen3-14B-GGUF',revision='af3732ec4e23a1dfff21a0479cd3545ace763e38')}
MODELS={m:a['alias'] for m,a in ARTIFACTS.items()}
PARENT_ACTUAL=BASE/'evidence/v36_b_minimum_gate_dev74_actual.json'
PARENT_HASHES={'plan':'890108eae8b436012d7dd3930b43f42d798e47e33298fb568654eda35356f021','key':'eaac777987fd97ad3de39256a666762877c00745fc35100425ef32bad173d978','manifest':'729b5ef527a40d8d5a415f8ba3ef3855a9368e0da310e05df1bb6dd431922fe1','seen':'69a8c6646032f8338c2e6acb655511edbbeeE9872631d61acbc0a9b55a23bfb5'.lower(),'actual':'3038235181a1fce6c52696a51de6b3e306bac20af56e98b3225c9d065eb3eb4f'}

def prior():
    paths={'plan':parent.PLAN,'key':parent.KEY,'manifest':parent.MANIFEST,'seen':parent.SEEN,'actual':PARENT_ACTUAL}
    raw={name:path.read_bytes() for name,path in paths.items()}
    if {n:sha(b) for n,b in raw.items()}!=PARENT_HASHES:raise ValueError('Dev74 parent identity drift')
    d={n:strict_json(b) for n,b in raw.items()};parent.validate(d['plan'],d['key'],d['manifest'])
    if d['seen']!=parent.seen(d['plan']):raise ValueError('parent seen drift')
    s=d['actual']['summary'];v=s['verdicts']
    if not s['comparison_complete'] or any(v[m]['operational_pass'] is not False for m in parent.MODELS):raise ValueError('parent gate not completed with failures')
    return d

def build():
    d=prior();oldkeys={x['dispatch_id']:x for x in d['key']};rows=[];keys=[]
    for r in d['plan']:
        if r['model']!='8b':continue
        rr=deepcopy(r);i=sha(('b75:14b:'+r['dispatch_id']).encode())[:32]
        rr.update(dispatch_id=i,model='14b');rr['payload']['model']=MODELS['14b'];rows.append(rr)
        k=deepcopy(oldkeys[r['dispatch_id']]);k['dispatch_id']=i;keys.append(k)
    if len(rows)!=24 or len({r['dispatch_id'] for r in rows})!=24 or {r['dispatch_id'] for r in rows}&set(oldkeys):raise ValueError('roster')
    return rows,keys

def manifest(rows,keys):return dict(schema='v36_b75_minimum_gate_14b_extension_v1',root=ROOT,template=TEMPLATE,parent_hashes=PARENT_HASHES,parent_commit='ce3858aaaada97b7046fe56721b3eb70dac0532c',planned=24,per_model=24,model_artifacts=ARTIFACTS,domains=list(DOMAINS),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),runtime=RUNTIME,guards=GUARDS,policy=POLICY,model_comparison_scope='append-only same Dev74 prompts/order/keys and requested runtime settings, 14B Q4_K_M only, parent complete but no pass, same related family (no new independent corpus); exact prompt reuse intentional, no training or retroactive threshold change; smallest observed passing among four tested artifacts if every result is qualified',scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(rows,keys,m):
    if (rows,keys)!=build() or m!=manifest(rows,keys):raise ValueError('plan mismatch')
    return True

def screen(candidate):
    # Same exact prompts, root, and template; parent already excludes them. No fabricated new family.
    prior();return parent.screen(candidate)
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);validate(rows,keys,m)
    for path,b in ((PLAN,rows),(KEY,keys),(MANIFEST,m)):path.open('xb').write(canonical(b))
    print(m)
