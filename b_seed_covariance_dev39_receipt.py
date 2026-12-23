"""Append-only Dev39 live receipt, exact raw HTTP replay and fixed-seed diagnostics."""
import base64
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json,from_http,decode
from b_seed_covariance_dev39_plan import load,PLAN,KEY
from b_seed_covariance_dev39_math import describe
from b_structured_oracle_dev04 import STEP
PATH=BASE/'evidence/v36_b_seed_covariance_dev39_receipt_2026-12-23.json'
PRE='cb2034aa90a9bd1662216b78a1a1a9d3b5f64004'
PLAN_PIN='e05b55adbbd055634f4d55c8fc500b4b0f29072dfe298e857e78f1dfe92bffbc'
KEY_PIN='78abc8664232c6fe5bafff4168e10fc8f135f7187ad663d8e28733ddc1b779ae'
RUNNER_PIN='4336fec688b19ad831abcae483f33cb4146c0dcd11dd704adea7ac5cb4605879'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(p):return strict_json(p.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def inputs():
    p,k,m=load()
    require(sha(PLAN.read_bytes())==PLAN_PIN and sha(KEY.read_bytes())==KEY_PIN,'plan/key pins')
    require(sha((BASE/'run_b_seed_covariance_dev39_windows.py').read_bytes())==RUNNER_PIN,'runner pin')
    return p,k,m
def summarize(plan,key,observations):
    rr={r['dispatch_id']:r for r in plan};kk={r['dispatch_id']:r for r in key}
    require(not set(observations)-set(rr),'unexpected observation')
    out={}
    for model in MODELS:
        obs={};counts=Counter(planned=54,observed=0,transport_ok=0,format_numeric=0,grid_valid=0,oracle_match=0)
        ledger=[]
        for r in plan:
            if r['model']!=model:continue
            ident=r['dispatch_id'];o=observations.get(ident)
            v=decode(o['text']) if o and o['status']=='ok' else None
            if o:obs[(r['seed'],r['arm'])]=o
            counts['observed']+=o is not None
            counts['transport_ok']+=bool(o and o['status']=='ok')
            counts['format_numeric']+=v is not None
            grid=v is not None and v%STEP==0
            counts['grid_valid']+=grid
            match=v==F(kk[ident]['grid']) if grid else None;counts['oracle_match']+=match is True
            ledger.append(dict(dispatch_id=ident,seed=r['seed'],arm=r['arm'],observed=o is not None,
                value=str(v) if v is not None else None,grid_valid=grid,oracle_grid=kk[ident]['grid'],oracle_match=match))
        out[model]=dict(counts=dict(counts),paired_seed=describe(obs),ledger=ledger)
    return out
def export(root):
    plan,key,m=inputs();obs={};runs=[]
    baseline={x['metadata']['model']:x['metadata'] for x in read(BASE/'evidence/v36_b_grammar_2026-12-22.json')['runs']}
    for model in MODELS:
        dirs=list(root.glob('probe-bseedcovariance-'+model+'-*'))
        require(len(dirs)==1,'one run folder per model')
        p=dirs[0];meta=read(p/'metadata.json');actual=read(p/'plan.json');report=read(p/'report.json')
        expected=[dict(label=r['root']+':'+str(r['seed'])+':'+r['arm'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in plan if r['model']==model]
        require(actual==expected and meta['planned']==54 and meta['model']==model and meta['fixture_sha256']==PLAN_PIN and meta['runner_sha256']==RUNNER_PIN,'dispatch/meta mismatch')
        meta['command']=[a.replace(str(root),'<workspace>') for a in meta['command']]
        for field in ('model_sha256','runtime','grammar','command'):require(meta[field]==baseline[model][field],'runtime drift: '+field)
        captured=[];observed=report['rows']
        require(report['planned']==54 and report['observed']==len(observed)<=54,'report count')
        require(report['not_observed']==[x['label'] for x in expected[len(observed):]],'missing order')
        require(bool(report['technical_stop'])==bool(observed and observed[-1]['details']['technical_flags']),'technical stop mismatch')
        for q,o in zip(expected,observed):
            ident=q['dispatch_id']
            require(o['dispatch_id']==ident and o['label']==q['label'] and ident not in obs,'row identity')
            require(o==read(p/(ident+'-result.json')),'row data')
            v=p/(ident+'-http.json');raw=v.read_bytes() if v.exists() else None
            if raw is not None:
                parsed=from_http(dict(case_id=ident,payload=q['payload']),raw)
                require(parsed['text']==o['raw_text'],'raw body')
                if o['details']['technical_flags']:parsed.update(status='technical_error',reason='runner_flags:'+','.join(o['details']['technical_flags']))
            else:
                require(o['status']!='ok','missing success body')
                parsed=dict(case_id=ident,status='technical_error',text=o['raw_text'],reason='transport:'+o['status'])
            obs[ident]=parsed
            e=p/(ident+'-http-error.bin');err=e.read_bytes() if e.exists() else None
            captured.append(dict(dispatch_id=ident,request=q['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,
                                 http_error=wire(err) if err is not None else None,parsed=parsed))
        props=read(p/'server_props.json') if (p/'server_props.json').exists() else None
        if props is not None:require(props['model_alias']==MODELS[model] and props['total_slots']==1 and props['default_generation_settings']['n_ctx']==2048,'server properties')
        runs.append(dict(directory=p.name,metadata=meta,server_props=props,server_log_sha256=sha((p/'server.log').read_bytes()),
                         technical_stop=report['technical_stop'],rows=captured))
    return dict(schema='methodology_b_seed_covariance_dev39_receipt_v1',pre_inference_commit=PRE,plan_sha256=PLAN_PIN,key_sha256=KEY_PIN,
        runs=runs,summary=summarize(plan,key,obs),scientific_acceptance=False,independence_claimed=False,model_training=False)
def replay(d):
    plan,key,m=inputs();rr={r['dispatch_id']:r for r in plan};obs={}
    require(d['pre_inference_commit']==PRE and d['plan_sha256']==PLAN_PIN and d['key_sha256']==KEY_PIN,'receipt binding')
    for run in d['runs']:
        for row in run['rows']:
            ident=row['dispatch_id'];r=rr[ident]
            require(ident not in obs and r['payload']==row['request'] and r['model']==run['metadata']['model'],'replay roster')
            if row['raw_http'] is not None:
                raw=base64.b64decode(row['raw_http']['base64'],validate=True)
                require(sha(raw)==row['raw_http']['sha256'],'HTTP digest')
                o=from_http(dict(case_id=ident,payload=r['payload']),raw)
                if row['observation']['details']['technical_flags']:o.update(status='technical_error',reason='runner_flags:'+','.join(row['observation']['details']['technical_flags']))
                require(o==row['parsed'],'raw replay')
            else:require(row['parsed']['status']=='technical_error','missing wire')
            if row['http_error'] is not None:
                e=base64.b64decode(row['http_error']['base64'],validate=True);require(sha(e)==row['http_error']['sha256'],'HTTP error digest')
            obs[ident]=row['parsed']
    require(summarize(plan,key,obs)==d['summary'],'summary replay')
    return d
if __name__=='__main__':
    d=export(BASE.parent);replay(d);raw=canonical(d);PATH.open('xb').write(raw)
    print(sha(raw),{p:{'counts':v['counts'],'paired':{k:v['paired_seed'][k] for k in ('counts','raw_complete_seeds','strict_logit_complete_seeds','raw_covariance_rank')}} for p,v in d['summary'].items()})