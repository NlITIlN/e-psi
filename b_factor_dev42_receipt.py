"""Exact B42 receipt replay. B39 raw receipt is the fixed matched baseline."""
import base64
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json,from_http
from b_factor_dev42_plan import load,PLAN,KEY,GRAMMARS,CONDS
from b_factor_dev42_math import compare
from b_seed_covariance_dev39_receipt import PATH as OLD_PATH,replay as old_replay
PATH=BASE/'evidence/v36_b_factor_dev42_receipt_2026-12-23.json'
PRE='933f1fd22165dac0e6c332b5adcb48b940add074'
RUNNER_PIN='17a608e63e5931134e23593855bab411ac35d3bf9e125e629ebe8c85bc10a9b6'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(p):return strict_json(p.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def inputs():
    plan,key,m=load()
    require(sha(OLD_PATH.read_bytes())==m['baseline_receipt_sha256'],'baseline pin')
    require(sha((BASE/'run_b_factor_dev42_windows.py').read_bytes())==RUNNER_PIN,'runner pin')
    old=old_replay(read(OLD_PATH))
    obs={r['dispatch_id']:r['parsed'] for run in old['runs'] for r in run['rows']}
    return plan,key,m,old,obs
def export(root):
    plan,key,m,old,obs=inputs();new={};runs=[]
    baseline={x['metadata']['model']:x['metadata'] for x in old['runs']}
    for cond in CONDS:
        kind='b42'+cond
        for model in MODELS:
            dirs=list(root.glob('probe-'+kind+'-'+model+'-*'))
            require(len(dirs)==1,'one run folder per condition/model')
            p=dirs[0];meta=read(p/'metadata.json');actual=read(p/'plan.json');report=read(p/'report.json')
            expected=[dict(label=r['root']+':'+str(r['seed'])+':'+r['arm'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in plan if r['model']==model and r['condition']==cond]
            require(actual==expected and meta['planned']==18 and meta['model']==model and meta['kind']==kind and meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==RUNNER_PIN,'dispatch/meta mismatch')
            meta['command']=[a.replace(str(root),'<workspace>') for a in meta['command']]
            for field in ('model_sha256','runtime'):require(meta[field]==baseline[model][field],'runtime drift: '+field)
            expected_cmd=baseline[model]['command'].copy();expected_cmd[expected_cmd.index('--grammar')+1]=GRAMMARS[cond]
            require(meta['command']==expected_cmd and meta['grammar']==GRAMMARS[cond],'grammar/runtime')
            captured=[];observed=report['rows']
            require(report['planned']==18 and report['observed']==len(observed)<=18,'report count')
            require(report['not_observed']==[x['label'] for x in expected[len(observed):]],'missing order')
            require(bool(report['technical_stop'])==bool(observed and observed[-1]['details']['technical_flags']),'technical stop mismatch')
            for q,o in zip(expected,observed):
                ident=q['dispatch_id']
                require(o['dispatch_id']==ident and o['label']==q['label'] and ident not in new,'row identity')
                require(o==read(p/(ident+'-result.json')),'row data')
                v=p/(ident+'-http.json');raw=v.read_bytes() if v.exists() else None
                if raw is not None:
                    parsed=from_http(dict(case_id=ident,payload=q['payload']),raw)
                    require(parsed['text']==o['raw_text'],'raw body')
                    if o['details']['technical_flags']:parsed.update(status='technical_error',reason='runner_flags:'+','.join(o['details']['technical_flags']))
                else:
                    require(o['status']!='ok','missing success body')
                    parsed=dict(case_id=ident,status='technical_error',text=o['raw_text'],reason='transport:'+o['status'])
                new[ident]=parsed
                e=p/(ident+'-http-error.bin');err=e.read_bytes() if e.exists() else None
                captured.append(dict(dispatch_id=ident,request=q['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,http_error=wire(err) if err is not None else None,parsed=parsed))
            props=read(p/'server_props.json') if (p/'server_props.json').exists() else None
            if props is not None:require(props['model_alias']==MODELS[model] and props['total_slots']==1 and props['default_generation_settings']['n_ctx']==2048,'server properties')
            runs.append(dict(directory=p.name,metadata=meta,server_props=props,server_log_sha256=sha((p/'server.log').read_bytes()),technical_stop=report['technical_stop'],rows=captured))
    return dict(schema='methodology_b42_factor_receipt_v1',pre_inference_commit=PRE,plan_sha256=m['plan_sha256'],key_sha256=m['key_sha256'],
                baseline_receipt_sha256=m['baseline_receipt_sha256'],runs=runs,summary=compare(plan,key,obs,new),scientific_acceptance=False,model_training=False)
def replay(d):
    plan,key,m,old,obs=inputs();rr={r['dispatch_id']:r for r in plan};new={}
    require(d['pre_inference_commit']==PRE and d['plan_sha256']==m['plan_sha256'] and d['key_sha256']==m['key_sha256'] and d['baseline_receipt_sha256']==m['baseline_receipt_sha256'],'receipt binding')
    roster=set()
    for run in d['runs']:
        meta=run['metadata'];g=(meta['kind'],meta['model']);require(g not in roster,'duplicate run group');roster.add(g)
        ids=[r['dispatch_id'] for r in plan if r['model']==meta['model'] and 'b42'+r['condition']==meta['kind']]
        require([r['dispatch_id'] for r in run['rows']]==ids[:len(run['rows'])],'run roster order')
        for row in run['rows']:
            ident=row['dispatch_id'];r=rr[ident]
            require(ident not in new and r['payload']==row['request'] and r['model']==meta['model'] and 'b42'+r['condition']==meta['kind'],'replay roster')
            if row['raw_http'] is not None:
                raw=base64.b64decode(row['raw_http']['base64'],validate=True)
                require(sha(raw)==row['raw_http']['sha256'],'HTTP digest')
                o=from_http(dict(case_id=ident,payload=r['payload']),raw)
                if row['observation']['details']['technical_flags']:o.update(status='technical_error',reason='runner_flags:'+','.join(row['observation']['details']['technical_flags']))
                require(o==row['parsed'],'raw replay')
            else:require(row['parsed']['status']=='technical_error','missing wire')
            if row['http_error'] is not None:
                e=base64.b64decode(row['http_error']['base64'],validate=True);require(sha(e)==row['http_error']['sha256'],'HTTP error digest')
            new[ident]=row['parsed']
    require(roster=={('b42'+c,m) for c in CONDS for m in MODELS},'run census')
    require(compare(plan,key,obs,new)==d['summary'],'summary replay')
    return d
if __name__=='__main__':
    d=export(BASE.parent);replay(d);raw=canonical(d);PATH.open('xb').write(raw)
    print(sha(raw),d['summary']['groups'])