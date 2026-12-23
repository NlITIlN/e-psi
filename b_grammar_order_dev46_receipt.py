"""B46 paired grammar order receipt. No model-state or causality inference from paired difference."""
from collections import Counter
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json
from b_grammar_order_dev46_plan import PLAN,KEY,MANIFEST,GRAMMAR,PREVIOUS,PREVIOUS_SHA,validate
from b_report_identification_dev45_receipt import read,wire,unwire,require,project,parse,summarize,outcome,replay as replay45
PRE='623b9276d5ce2a20ea02e5734f9c5113a43d9e5f'
PIN='83c649d79bc60558903061c4eb26e36e8349ffc73b57b67dc76cac014bf39b4f'
PATH=BASE/'evidence/v36_b_grammar_order_dev46_receipt.json'
KIND='b46order'
def inputs():
    p,k,m=map(read,(PLAN,KEY,MANIFEST));validate(p,k,m)
    require(sha((BASE/'run_b_grammar_order_dev46_windows.py').read_bytes())==PIN,'runner pin')
    require(sha(PREVIOUS.read_bytes())==PREVIOUS_SHA,'baseline pin')
    baseline=replay45(read(PREVIOUS))
    runs={r['metadata']['model']:r['metadata'] for r in baseline['runs']}
    old={x['dispatch_id']:x['parsed'] for r in baseline['runs'] for x in r['rows']}
    return p,k,m,runs,old
def meta_check(meta,model,m,base):
    require(meta['kind']==KIND and meta['model']==model and meta['planned']==12 and meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==PIN,'metadata binding')
    require(meta['runtime']==base['runtime'] and meta['model_sha256']==base['model_sha256'],'runtime / model drift')
    cmd=base['command'].copy();cmd[cmd.index('--grammar')+1]=GRAMMAR
    require(meta['command']==cmd and meta['grammar']==GRAMMAR,'grammar/runtime drift')
def comparison(p,k,old,new):
    from fractions import Fraction as F
    key={x['dispatch_id']:x for x in k}
    require(set(new)<=set(key),'unexpected observation')
    rows=[];groups={}
    for r in p:
        i=r['dispatch_id'];b=r['baseline_dispatch_id'];a=old.get(b);z=new.get(i)
        x=outcome(a,key[i]);y=outcome(z,key[i]);paired=x['kind'] is not None and y['kind'] is not None
        same_raw=(a['text']==z['text']) if paired else None
        same_mode=(x['kind']==y['kind']) if paired else None
        same_exact=(x['required_match']==y['required_match']) if paired else None
        same_numeric=(x['value']==y['value']) if paired and x['kind']==y['kind']=='numeric' else None
        delta=str(F(y['abs_grid'])-F(x['abs_grid'])) if x['abs_grid'] is not None and y['abs_grid'] is not None else None
        group=groups.setdefault(r['model']+':'+r['state'],Counter())
        group['planned']+=1;group['paired_qualified']+=paired
        group['byte_equal_raw_answer']+=same_raw is True;group['mode_equal']+=same_mode is True
        group['exact_match_equal']+=same_exact is True;group['numeric_paired']+=same_numeric is not None
        group['numeric_equal']+=same_numeric is True;group['old_required_match']+=x['required_match'] is True
        group['new_required_match']+=y['required_match'] is True
        rows.append(dict(model=r['model'],seed=r['seed'],state=r['state'],query=r['query'],dispatch_id=i,baseline_dispatch_id=b,
            old=x,new=y,paired_qualified=paired,raw_answer_byte_equal=same_raw,mode_equal=same_mode,required_match_equal=same_exact,numeric_equal=same_numeric,delta_abs_grid=delta))
    return dict(groups={g:dict(v) for g,v in groups.items()},rows=rows,new_state_summary=summarize(p,k,new),scientific_acceptance=False,independence_claimed=False,imputed=False)
def export(root):
    p,k,m,base,old=inputs();obs={};runs=[]
    for model in MODELS:
        dirs=list(root.glob('probe-'+KIND+'-'+model+'-*'));require(len(dirs)==1,'one run folder per model')
        d=dirs[0];meta=read(d/'metadata.json');meta['command']=[a.replace(str(root),'<workspace>') for a in meta['command']];meta_check(meta,model,m,base[model])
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
    return dict(schema='methodology_b46_grammar_order_receipt_v1',pre_inference_commit=PRE,plan_sha256=m['plan_sha256'],key_sha256=m['key_sha256'],baseline_sha256=PREVIOUS_SHA,runs=runs,summary=comparison(p,k,old,obs),scientific_acceptance=False,model_training=False)
def replay(d):
    p,k,m,base,old=inputs();obs={};models=set()
    require(d['pre_inference_commit']==PRE and d['plan_sha256']==m['plan_sha256'] and d['key_sha256']==m['key_sha256'] and d['baseline_sha256']==PREVIOUS_SHA,'receipt binding')
    for run in d['runs']:
        meta=run['metadata'];model=meta['model'];require(model not in models and model in MODELS,'run roster');models.add(model);meta_check(meta,model,m,base[model])
        expected=project(p,model);require([x['dispatch_id'] for x in run['rows']]==[x['dispatch_id'] for x in expected[:len(run['rows'])]],'order')
        for q,row in zip(expected,run['rows']):
            i=q['dispatch_id'];o=row['observation'];require(i not in obs and row['request']==q['payload'] and o['dispatch_id']==i and o['label']==q['label'],'row binding')
            raw=unwire(row['raw_http']) if row['raw_http'] else None
            if row['http_error']:unwire(row['http_error'])
            parsed=parse(q,o,raw);require(parsed==row['parsed'],'replay parse');obs[i]=parsed
    require(models==set(MODELS),'run census')
    require(comparison(p,k,old,obs)==d['summary'],'replay summary')
    return d
if __name__=='__main__':
    d=export(BASE.parent);replay(d);raw=canonical(d);PATH.open('xb').write(raw)
    print(sha(raw),d['summary']['groups'])