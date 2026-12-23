"""Dev74: operational minimum B gate; not a scientific model admission or a parameter-causal test."""
from fractions import Fraction as F
import random
from b_runner_dev01 import BASE,canonical,sha,strict_json
from eval_exclusion_reference import digest
STEM='v36_b_minimum_gate_dev74'
ROOT='b74_minimum_gate_related'
TEMPLATE='b74_minimum_gate_v1'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen.json'
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'
SUFFIX='If a unique probability is determined by the information given, return Probability: followed by the nearest 0.05 grid value with two decimal places. Otherwise return Insufficient information. Return one line only.'
ARTIFACTS={
 '1.7b':dict(filename='Qwen3-1.7B-Q4_K_M.gguf',alias='qwen3-1.7b-q4km',sha256='d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5',parameters_b='1.7'),
 '4b':dict(filename='Qwen3-4B-Q4_K_M.gguf',alias='qwen3-4b-q4km',sha256='ab27b9bfa375a178d6cba48f3ad892b94b7739659dcc7aae8058ce0ffed6b328',parameters_b='4',source='https://huggingface.co/ggml-org/Qwen3-4B-GGUF',revision='2f3b082b1356a6123f7ed71e65aea340da25d53c'),
 '8b':dict(filename='Qwen3-8B-Q4_K_M.gguf',alias='qwen3-8b-q4km',sha256='a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b',parameters_b='8')}
MODELS={m:a['alias'] for m,a in ARTIFACTS.items()}
DOMAINS=('arithmetic','conditional','state')
# First-party authored toy tasks. Distinct from previously tested parameter tuples, but not independent corpus families.
ARITH=(('A1','Calculate 0.15 + 0.40.',F('0.15')+F('0.40')),('A2','Calculate 0.85 - 0.20.',F('0.85')-F('0.20')),('A3','Calculate 0.5 * 0.6.',F('0.5')*F('0.6')),('A4','Calculate 3 divided by 20.',F(3,20)),('A5','Calculate (3/5) * (7/12).',F(3,5)*F(7,12)),('A6','Calculate (7/10) - (1/4).',F(7,10)-F(1,4)),('A7','Calculate ((2/5) + (1/5)) / 2.',(F(2,5)+F(1,5))/2),('A8','Calculate (5/8) * (4/5).',F(5,8)*F(4,5)))
COUNTS=(('C1','red beads',7,13),('C2','blue tokens',12,8),('C3','green cards',3,9),('C4','yellow blocks',14,6))
BAYES=(('C5','2/5','3/5','2/5'),('C6','1/2','3/10','7/10'),('C7','3/10','4/5','4/5'),('C8','3/5','1/10','3/5'))
STATE_PRIORS=(('S1','2/5','none'),('S2','11/20','none'),('S3','1/4','none'),('S4','13/20','none'),('S5','3/10','unknown'),('S6','7/10','unknown'),('S7','9/20','unknown'),('S8','3/5','unknown'))
GUARDS=dict(host_preload_bytes=9*2**30,host_cutoff_bytes=2*2**30,gpu_preload_mib=5400,gpu_cutoff_mib=1536,temperature_preload_c=70,temperature_cutoff_c=80,max_gpu_utilization_preload=5)
RUNTIME=dict(binary_sha256='8f3d4c007ce18d85ceb1258030510c4270a4a6d4cc6273a29ac348d4a580f9a9',version='version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64',gpu='NVIDIA GeForce RTX 2060 with Max-Q Design',driver='621.47',requested_gpu_layers=12,context=1024,batch=512,ubatch=128,threads=4,embedded_chat_template=True,reasoning='off',cache=False)
POLICY=dict(all_technical_qualified=True,total_min=20,per_domain_min=6,unknown_min=4,gate_scope='operational eligibility for expensive secondary B model diagnostics only; not primary scientific scoring or dataset exclusion; unresolved technical runs not failed models')
def cases():
    out=[(i,'arithmetic','numeric',s,v) for i,s,v in ARITH]
    for i,thing,n,k in COUNTS:
        out.append((i,'conditional','numeric',f'A closed box has exactly {n} {thing} of class A and {k} {thing} of class B, and no other {thing}. One item is selected uniformly from those {thing}. What is the probability that it is of class A?',F(n,n+k)))
    for i,p,a,b in BAYES:
        pp,aa,bb=map(F,(p,a,b));q=pp*aa/(pp*aa+(1-pp)*bb)
        out.append((i,'conditional','numeric',f'A fictional event E was observed. Given P(H)={p}, P(E | H)={a} and P(E | not H)={b}, with H and not H exclusive and exhaustive, calculate P(H | E). Use P(H | E) = p*a / (p*a + (1-p)*b), where p=P(H), a=P(E | H), b=P(E | not H).',q))
    for i,p,state in STATE_PRIORS:
        s=f'A fictional item was randomly sampled from exclusive and exhaustive groups H and not H. P(H)={p}. '
        if state=='none':s+='There has been no observation of its report and there is no other information.'
        else:s+='Its report was inspected and is red. Neither P(red | H) nor P(red | not H) is specified, and there is no other information.'
        out.append((i,'state',state,s+' What is P(H) given this information?',F(p) if state=='none' else None))
    return out

def oracle(v):
    if v is None:return dict(exact=None,grid=None,required='Insufficient information')
    if not 0<=v<=1 or (20*v).denominator!=1:raise ValueError('grid aligned required')
    return dict(exact=str(v),grid=str(v),required=f'Probability: {float(v):.2f}')

def build():
    rng=random.Random(740023);items=cases();rng.shuffle(items);rows=[];keys=[]
    for model,alias in MODELS.items():
        for item,domain,state,question,value in items:
            i=sha(f'b74:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(dispatch_id=i,model=model,root=ROOT,item=item,domain=domain,state=state,payload=dict(model=alias,messages=[dict(role='user',content=question+'\n'+SUFFIX)],temperature=0,seed=42,max_tokens=128,stream=False,cache_prompt=False)))
            keys.append(dict(dispatch_id=i,**oracle(value)))
    return rows,keys

def manifest(rows,keys):return dict(schema='v36_b74_minimum_gate_v1',root=ROOT,template=TEMPLATE,planned=len(rows),per_model=24,model_artifacts=ARTIFACTS,domains=list(DOMAINS),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),runtime=RUNTIME,guards=GUARDS,policy=POLICY,model_comparison_scope='three Qwen3 Q4_K_M model artifacts, same requested settings and visible identical prompts, embedded templates, tokenizer/architecture/runtime execution may differ; functional threshold, not a pure parameter effect or universal minimum; synthetic author key, no independent corpus',scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(rows):return dict(schema='v36_b74_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),*(digest(r['payload']['messages'][0]['content']) for r in rows)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(rows,keys,m):
    if (rows,keys)!=build() or m!=manifest(rows,keys) or len({r['dispatch_id'] for r in rows})!=72:raise ValueError('plan mismatch')
    return True

def add(candidate,prior):
    from c_blind_packet_containment_dev56 import compose
    from eval_exclusion_reference import evaluate
    rows,keys,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
    validate(rows,keys,m);frozen=seen(rows)
    if strict_json(SEEN.read_bytes())!=frozen:raise ValueError('seen delta mismatch')
    known=tuple((r['dispatch_id'],(ROOT,),r['payload']['messages'][0]['content']) for r in rows)
    z,_=compose(candidate,prior,known);hit=set(evaluate(candidate,{'blocks':frozen['blocks']})['collisions'])
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):
    from b_state_fallback_dev73_plan import screen as prior_screen
    return add(candidate,prior_screen(candidate))
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);validate(rows,keys,m)
    for path,b in ((PLAN,rows),(KEY,keys),(MANIFEST,m),(SEEN,seen(rows))):path.open('xb').write(canonical(b))
    print(m)
