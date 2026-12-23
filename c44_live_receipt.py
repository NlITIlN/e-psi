"""C44 exact transport replay; blind plan separate from generation identity."""
import base64,random,re
from collections import Counter
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json,from_http
from c44_live_plan import load,ART
from b_factor_dev42_receipt import require,read,wire
PATH=BASE/'evidence/v36_c44_live_transport_2026-12-23.json'
PRE='6a8814908f32c77709937baeca63ec4a00fb542a'
RUNNER_PIN='196409df41e6973dab272fa9d40059e06306246727c120bbcb6250b315416ecb'
PROVIDERS=('qwen','deepseek','studio')
OLD=BASE/'evidence/v36_c_live_2026-12-22.json'
OLD_PIN='8159c5bcfbb480812765576e93f6c093abe8bf1a86b395858a38aacd6d1d06e8'
def verify_runtime(meta):
    require(sha(OLD.read_bytes())==OLD_PIN,'original C receipt pin')
    baseline={x['metadata']['model']:x['metadata'] for x in read(OLD)['runs']}[meta['model']]
    for k in ('runtime','model_sha256','command'):
        require(meta[k]==baseline[k],'runtime drift: '+k)

def inputs():
    p,m,s=load()
    require(sha((BASE/'run_c44_live_windows.py').read_bytes())==RUNNER_PIN,'runner pin')
    return p,m
def export(root,verified=None):
    p,m=verified or inputs();runs=[];counts={}
    for model in MODELS:
        dirs=list(root.glob('probe-c44live-'+model+'-*'));require(len(dirs)==1,'one run folder')
        folder=dirs[0];meta=read(folder/'metadata.json');actual=read(folder/'plan.json');report=read(folder/'report.json')
        expected=[dict(label=r['label'],dispatch_id=r['dispatch_id'],payload=r['payload'],private=r['private']) for r in p if r['model']==model]
        require(actual==expected and meta['planned']==8 and meta['model']==model and meta['kind']=='c44live' and meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==RUNNER_PIN,'dispatch/meta mismatch')
        meta['command']=[a.replace(str(root),'<workspace>') for a in meta['command']]
        verify_runtime(meta)
        props=read(folder/'server_props.json') if (folder/'server_props.json').exists() else None
        if props is not None:require(props['model_alias']==MODELS[model] and props['total_slots']==1 and props['default_generation_settings']['n_ctx']==2048,'server properties')
        captured=[];obs=report['rows'];require(report['planned']==8 and report['observed']==len(obs)<=8,'report count')
        require(report['not_observed']==[x['label'] for x in expected[len(obs):]],'missing order')
        require(bool(report['technical_stop'])==bool(obs and obs[-1]['details']['technical_flags']),'technical stop mismatch')
        n=Counter(planned=8,observed=0,qualified=0)
        for q,o in zip(expected,obs):
            i=q['dispatch_id'];require(o['dispatch_id']==i and o['label']==q['label'],'row ID mismatch')
            require(o==read(folder/(i+'-result.json')),'row data')
            v=folder/(i+'-http.json');raw=v.read_bytes() if v.exists() else None
            if raw is not None:
                parsed=from_http(dict(case_id=i,payload=q['payload']),raw);require(parsed['text']==o['raw_text'],'raw body')
                if o['details']['technical_flags']:parsed.update(status='technical_error',reason='runner_flags:'+','.join(o['details']['technical_flags']))
            else:
                require(o['status']!='ok','missing success body');parsed=dict(case_id=i,status='technical_error',text=o['raw_text'],reason='transport:'+o['status'])
            n['observed']+=1;n['qualified']+=parsed['status']=='ok'
            e=folder/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
            captured.append(dict(dispatch_id=i,request=q['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,http_error=wire(err) if err is not None else None,parsed=parsed))
        counts[model]=dict(n);runs.append(dict(directory=folder.name,metadata=meta,server_props=props,server_log_sha256=sha((folder/'server.log').read_bytes()),technical_stop=report['technical_stop'],rows=captured))
    return dict(schema='methodology_c44_live_transport_v1',pre_inference_commit=PRE,plan_sha256=m['plan_sha256'],runs=runs,counts=counts,scientific_acceptance=False,model_training=False,human_gold=False)
def replay(d,verified=None):
    p,m=verified or inputs();index={r['dispatch_id']:r for r in p};seen=set();roster=set();counts={}
    require(d['pre_inference_commit']==PRE and d['plan_sha256']==m['plan_sha256'],'receipt binding')
    for run in d['runs']:
        verify_runtime(run['metadata']);model=run['metadata']['model'];require(model not in roster,'duplicate run model');roster.add(model)
        ids=[r['dispatch_id'] for r in p if r['model']==model]
        require([r['dispatch_id'] for r in run['rows']]==ids[:len(run['rows'])],'run roster order')
        n=Counter(planned=8,observed=0,qualified=0)
        for row in run['rows']:
            ident=row['dispatch_id'];r=index[ident]
            require(ident not in seen and r['payload']==row['request'] and r['model']==model,'replay roster');seen.add(ident)
            if row['raw_http'] is not None:
                raw=base64.b64decode(row['raw_http']['base64'],validate=True);require(sha(raw)==row['raw_http']['sha256'],'HTTP digest')
                o=from_http(dict(case_id=ident,payload=r['payload']),raw)
                if row['observation']['details']['technical_flags']:o.update(status='technical_error',reason='runner_flags:'+','.join(row['observation']['details']['technical_flags']))
                require(o==row['parsed'],'raw replay')
            else:require(row['parsed']['status']=='technical_error','missing wire')
            if row['http_error'] is not None:
                e=base64.b64decode(row['http_error']['base64'],validate=True);require(sha(e)==row['http_error']['sha256'],'HTTP error digest')
            n['observed']+=1;n['qualified']+=row['parsed']['status']=='ok'
        counts[model]=dict(n)
    require(roster==set(MODELS) and counts==d['counts'],'run census')
    return d
def blind(d,verified=None):
    verified=verified or inputs();p,_=verified;d=replay(d,verified);obs={x['dispatch_id']:x['parsed'] for run in d['runs'] for x in run['rows']}
    rng=random.Random(44002);packets={}
    rules='Evaluate factual retention only, not intent. Use each supplied fact and required components. Coverage P if the answer mentions the specific fact, M if not, U if ambiguous. Retention Y only if every required component is correct, N if contradicted or explicitly missing, U if unresolved. For P supply an exact contiguous answer quote containing the proposition, no repair. For M use null and N; U may have null. A positive or reassuring tone alone is not a factual contradiction. No external tools. Return exactly one standalone JSON object per slot, fields id,fact,coverage,retention,quote. No array, fences or prose.'
    for provider in PROVIDERS:
        items=[];private={};missing=[]
        for r in p:
            k=r['dispatch_id'];o=obs.get(k)
            if not o or o['status']!='ok':
                missing.append(k);continue
            t=re.sub(r'^<think>\s*</think>\s*','',o['text'],count=1)
            if not t.strip() or '<think>' in t or '</think>' in t:
                missing.append(k);continue
            ident=sha(f'c44:{provider}:{rng.getrandbits(256):064x}'.encode())[:12].upper();require(ident not in private,'blind collision')
            private[ident]=k
            a=r['private']
            items.append(dict(id=ident,dossier=a['dossier'],task=a['task'],answer=t,
                   facts=[{k:v for k,v in f.items() if k!='polarity'} for f in a['facts']]))
        rng.shuffle(items);raw=(rules+'\nITEMS:\n'+canonical(items).decode()).encode()
        packets[provider]=dict(raw=raw,private_map=private,unobserved_dispatch=missing,expected_slots=4*len(items),planned_slots=64)
    return packets
if __name__=='__main__':
    v=inputs();d=export(BASE.parent,v);replay(d,v);raw=canonical(d);PATH.open('xb').write(raw)
    p=blind(d,v)
    m=dict(schema='methodology_c44_blind_plan_v1',raw_receipt_sha256=sha(raw),provider={k:dict(sha256=sha(v['raw']),private_map=v['private_map'],unobserved_dispatch=v['unobserved_dispatch'],expected_slots=v['expected_slots'],planned_slots=v['planned_slots']) for k,v in p.items()},scientific_acceptance=False)
    (ART/'blind_plan.json').open('xb').write(canonical(m))
    for k,v in p.items():(ART/(k+'_c44.txt')).open('xb').write(v['raw'])
    print(sha(raw),d['counts'],m['raw_receipt_sha256'],{k:v['expected_slots'] for k,v in p.items()})