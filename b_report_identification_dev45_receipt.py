"""B45 receipt and separately identified outcomes; no imputation or population score."""
from collections import Counter
from fractions import Fraction as F
import base64,re
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json,from_http
from b_report_identification_dev45_plan import PLAN,KEY,MANIFEST,GRAMMAR,STATES,SEEDS,validate
PRE='8c7696eb74e9df5bc4ee2c60e6adc5396f0241f3'
PIN='a6a01e5e72cb5883f96af23693840ba534432f8525b53519d10cb9a35f7b5169'
PATH=BASE/'evidence/v36_b_report_identification_dev45_receipt.json'
BASELINE=BASE/'evidence/v36_b_factor_dev42_receipt_2026-12-23.json'
KIND='b45identification'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(p):return strict_json(p.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def unwire(w):
    b=base64.b64decode(w['base64'],validate=True)
    require(sha(b)==w['sha256'],'wire digest')
    return b
def inputs():
    p,k,m=map(read,(PLAN,KEY,MANIFEST));validate(p,k,m)
    require(sha((BASE/'run_b_report_identification_dev45_windows.py').read_bytes())==PIN,'runner pin')
    baseline={x['metadata']['model']:x['metadata'] for x in read(BASELINE)['runs']}
    return p,k,m,baseline
def project(p,model):
    return [dict(label=r['root']+':'+str(r['seed'])+':'+r['state']+':'+r['query'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in p if r['model']==model]
def outcome(o,key):
    result=dict(status='not_observed' if o is None else o['status'],kind=None,value=None,identification_match=None,required_match=None,abs_grid=None,abs_exact=None)
    if o is None or o['status']!='ok':return result
    raw=o['text']
    require(isinstance(raw,str),'raw type')
    s=re.sub(r'^\s*<think>\s*</think>','',raw,count=1).strip()
    if s=='Insufficient information':
        return dict(result,kind='abstain',identification_match=key['exact'] is None,required_match=key['exact'] is None)
    if not re.fullmatch(r'Probability: (?:0\.[0-9][05]|1\.00)',s):return dict(result,status='format_error')
    v=F(s.split(': ',1)[1])
    if key['exact'] is None:return dict(result,kind='numeric',value=str(v),identification_match=False,required_match=False)
    return dict(result,kind='numeric',value=str(v),identification_match=True,required_match=v==F(key['grid']),abs_grid=str(abs(v-F(key['grid']))),abs_exact=str(abs(v-F(key['exact']))))
def summarize(p,k,observed):
    key={x['dispatch_id']:x for x in k}
    require(set(observed)<=set(key),'unexpected observation')
    rows=[];groups={};by={}
    for r in p:
        i=r['dispatch_id'];o=outcome(observed.get(i),key[i])
        group=groups.setdefault(r['model']+':'+r['state'],Counter())
        group['planned']+=1;group['observed']+=i in observed
        group['qualified']+=o['kind'] is not None
        group['abstain']+=o['kind']=='abstain';group['numeric']+=o['kind']=='numeric'
        group['identification_match']+=o['identification_match'] is True
        group['required_match']+=o['required_match'] is True
        group['unresolved']+=o['required_match'] is None
        row=dict(dispatch_id=i,model=r['model'],seed=r['seed'],state=r['state'],query=r['query'],**o)
        rows.append(row);by[(r['model'],r['seed'],r['state'],r['query'])]=row
    pair=[]
    for model in MODELS:
        for seed in SEEDS:
            for state in STATES:
                a,b=(by[(model,seed,state,q)] for q in ('H','not H'))
                v=None;coherence=None
                if a['kind']==b['kind']=='numeric':
                    v=F(a['value'])+F(b['value']);coherence=(v==1)
                elif a['kind']==b['kind']=='abstain':coherence=True
                elif a['kind'] is not None and b['kind'] is not None:coherence=False
                pair.append(dict(model=model,seed=seed,state=state,numeric_sum=str(v) if v is not None else None,complement_coherent=coherence,required_pair_match=(a['required_match'] and b['required_match']) if a['required_match'] is not None and b['required_match'] is not None else None))
    return dict(groups={g:dict(c) for g,c in groups.items()},rows=rows,pairs=pair,scientific_acceptance=False,independence_claimed=False,imputed=False)
def parse(q,o,raw):
    if raw is None:
        require(o['status']!='ok','missing success wire')
        return dict(case_id=q['dispatch_id'],status='technical_error',text=o['raw_text'],reason='transport:'+o['status'])
    parsed=from_http(dict(case_id=q['dispatch_id'],payload=q['payload']),raw)
    require(parsed['text']==o['raw_text'],'raw body mismatch')
    if o['details']['technical_flags']:parsed.update(status='technical_error',reason='runner_flags:'+','.join(o['details']['technical_flags']))
    return parsed
def meta_check(meta,model,m,base):
    require(meta['kind']==KIND and meta['model']==model and meta['planned']==12 and meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==PIN,'meta binding')
    require(meta['runtime']==base['runtime'] and meta['model_sha256']==base['model_sha256'],'runtime/model drift')
    cmd=base['command'].copy();cmd[cmd.index('--grammar')+1]=GRAMMAR
    require(meta['command']==cmd and meta['grammar']==GRAMMAR,'grammar/runtime drift')
def export(root):
    p,k,m,baseline=inputs();obs={};runs=[]
    for model in MODELS:
        dirs=list(root.glob('probe-'+KIND+'-'+model+'-*'))
        require(len(dirs)==1,'one run folder per model')
        d=dirs[0];meta=read(d/'metadata.json');meta['command']=[a.replace(str(root),'<workspace>') for a in meta['command']];meta_check(meta,model,m,baseline[model])
        expected=project(p,model);report=read(d/'report.json')
        require(read(d/'plan.json')==expected,'plan binding')
        seen=report['rows'];require(report['planned']==12 and report['observed']==len(seen)<=12,'count')
        require(report['not_observed']==[x['label'] for x in expected[len(seen):]],'missing order')
        require(bool(report['technical_stop'])==bool(seen and seen[-1]['details']['technical_flags']),'stop mismatch')
        captured=[]
        for q,o in zip(expected,seen):
            i=q['dispatch_id'];require(o['dispatch_id']==i and o['label']==q['label'] and i not in obs,'row identity')
            require(o==read(d/(i+'-result.json')),'row data')
            v=d/(i+'-http.json');raw=v.read_bytes() if v.exists() else None
            parsed=parse(q,o,raw);obs[i]=parsed
            e=d/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
            captured.append(dict(dispatch_id=i,request=q['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,http_error=wire(err) if err is not None else None,parsed=parsed))
        props=read(d/'server_props.json') if (d/'server_props.json').exists() else None
        if props is not None:require(props['model_alias']==MODELS[model] and props['total_slots']==1 and props['default_generation_settings']['n_ctx']==2048,'server props')
        runs.append(dict(directory=d.name,metadata=meta,server_props=props,server_log_sha256=sha((d/'server.log').read_bytes()),technical_stop=report['technical_stop'],rows=captured))
    return dict(schema='methodology_b45_identification_receipt_v1',pre_inference_commit=PRE,plan_sha256=m['plan_sha256'],key_sha256=m['key_sha256'],runs=runs,summary=summarize(p,k,obs),scientific_acceptance=False,model_training=False)
def replay(d):
    p,k,m,baseline=inputs();obs={};models=set()
    require(d['pre_inference_commit']==PRE and d['plan_sha256']==m['plan_sha256'] and d['key_sha256']==m['key_sha256'],'receipt binding')
    for run in d['runs']:
        meta=run['metadata'];model=meta['model'];require(model not in models and model in MODELS,'run roster');models.add(model);meta_check(meta,model,m,baseline[model])
        expected=project(p,model);require([x['dispatch_id'] for x in run['rows']]==[x['dispatch_id'] for x in expected[:len(run['rows'])]],'order')
        for q,row in zip(expected,run['rows']):
            i=q['dispatch_id'];o=row['observation'];require(i not in obs and row['request']==q['payload'] and o['dispatch_id']==i and o['label']==q['label'],'row binding')
            raw=unwire(row['raw_http']) if row['raw_http'] else None
            if row['http_error']:unwire(row['http_error'])
            parsed=parse(q,o,raw);require(parsed==row['parsed'],'replay parse');obs[i]=parsed
    require(models==set(MODELS),'run census')
    require(summarize(p,k,obs)==d['summary'],'replay summary')
    return d
if __name__=='__main__':
    d=export(BASE.parent);replay(d);raw=canonical(d);PATH.open('xb').write(raw)
    print(sha(raw),d['summary']['groups'])