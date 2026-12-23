"""B49 prior-value comparison with separate old/new exact references."""
from collections import Counter
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json
from b_prior_value_dev49_plan import PLAN,KEY,MANIFEST,GRAMMAR,PREVIOUS_SHA,validate,K45
PREVIOUS=BASE/"evidence/v36_b_report_identification_dev45_receipt.json"
from b_report_identification_dev45_receipt import read,wire,unwire,require,project,parse,summarize,outcome,replay as replay45
PRE='b83483dab9a4547051249291f1c0fc2a4ecaca4b'
PIN='92808f33cc914d09790e8adf37d75de218a373ad4992f2e9f0a05de38f34ad42'
PATH=BASE/'evidence/v36_b_prior_value_dev49_receipt.json'
KIND='b49prior'
def inputs():
    p,k,m=map(read,(PLAN,KEY,MANIFEST));validate(p,k,m)
    require(sha((BASE/'run_b_prior_value_dev49_windows.py').read_bytes())==PIN,'runner pin')
    require(sha(PREVIOUS.read_bytes())==PREVIOUS_SHA,'baseline pin')
    baseline=replay45(read(PREVIOUS))
    runs={r['metadata']['model']:r['metadata'] for r in baseline['runs']}
    old={x['dispatch_id']:x['parsed'] for r in baseline['runs'] for x in r['rows']}
    return p,k,m,runs,old
def meta_check(meta,model,m,base):
    require(meta['kind']==KIND and meta['model']==model and meta['planned']==12 and meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==PIN,'metadata binding')
    require(meta['runtime']==base['runtime'] and meta['model_sha256']==base['model_sha256'],'runtime / model drift')
    cmd=base['command'].copy()
    require(meta['command']==cmd and meta['grammar']==GRAMMAR,'grammar/runtime drift')
def paired_patterns(rows,arm):
    """Pattern flags overlap by design: prior equality is not a reasoning mechanism."""
    from fractions import Fraction as F
    pairs={}
    for r in rows:
        pairs.setdefault((r['model'],r['seed'],r['state']),{})[r['query']]=r
    results=[]
    for (model,seed,state),rr in sorted(pairs.items()):
        h,n=rr['H'],rr['not H'];a,b=h[arm],n[arm]
        identified=state!='unknown_red';qualified=a['kind'] is not None and b['kind'] is not None
        values=(F(a['value']),F(b['value'])) if qualified and a['kind']==b['kind']=='numeric' else None
        prior=F(2,5) if arm=='old' else F(3,5);ref_field=arm+'_reference_grid'
        ref=(F(h[ref_field]),F(n[ref_field])) if identified else None
        exact=(a['required_match'] and b['required_match']) if qualified else None
        results.append(dict(model=model,seed=seed,state=state,qualified=qualified,identified=identified,
            both_numeric=values is not None if qualified else None,
            both_abstain=a['kind']==b['kind']=='abstain' if qualified else None,
            target_pair_correct=exact,
            prior_vector_equal=values==(prior,1-prior) if values is not None else None,
            swapped_prior_vector_equal=values==(1-prior,prior) if values is not None else None,
            swapped_reference_equal=values==ref[::-1] if values is not None and ref is not None else None,
            complement_sum=str(sum(values)) if values is not None else None,
            complement_coherent=sum(values)==1 if values is not None else None,
            complement_consistent_but_wrong=sum(values)==1 and exact is False if values is not None and identified else None,
            unidentified_numeric_pair=values is not None if qualified and not identified else None))
    return results

def comparison(p,k,old,new):
    from fractions import Fraction as F
    key={x['dispatch_id']:x for x in k};oldkey={x['dispatch_id']:x for x in read(K45)}
    require(set(new)<=set(key),'unexpected observation')
    rows=[];groups={}
    for r in p:
        i=r['dispatch_id'];b=r['baseline_dispatch_id'];a=old.get(b);z=new.get(i)
        x=outcome(a,oldkey[b]);y=outcome(z,key[i]);paired=x['kind'] is not None and y['kind'] is not None
        same_raw=(a['text']==z['text']) if paired else None
        same_mode=(x['kind']==y['kind']) if paired else None
        same_exact=(x['required_match']==y['required_match']) if paired else None
        oldref=oldkey[b]['grid'];newref=key[i]['grid'];delta_ref=str(F(newref)-F(oldref)) if oldref is not None and newref is not None else None
        delta_num=str(F(y['value'])-F(x['value'])) if paired and x['kind']==y['kind']=='numeric' else None
        tracks_exact_grid_change=(F(delta_num)==F(delta_ref)) if delta_ref is not None and delta_num is not None else None
        prior_new=F(3,5) if r['query']=='H' else F(2,5)
        equals_new_queried_prior=(F(y['value'])==prior_new) if y['kind']=='numeric' else None
        equals_new_swapped_prior=(F(y['value'])==1-prior_new) if y['kind']=='numeric' else None
        equals_new_swapped_reference=(F(y['value'])==1-F(newref)) if y['kind']=='numeric' and newref is not None else None
        same_numeric=(x['value']==y['value']) if paired and x['kind']==y['kind']=='numeric' else None
        delta=str(F(y['abs_grid'])-F(x['abs_grid'])) if x['abs_grid'] is not None and y['abs_grid'] is not None else None
        group=groups.setdefault(r['model']+':'+r['state'],Counter())
        group['planned']+=1;group['paired_qualified']+=paired
        group['byte_equal_raw_answer']+=same_raw is True;group['mode_equal']+=same_mode is True
        group['exact_match_equal']+=same_exact is True;group['numeric_paired']+=same_numeric is not None
        group['numeric_equal']+=same_numeric is True;group['old_required_match']+=x['required_match'] is True
        group['new_required_match']+=y['required_match'] is True
        group['reference_change_comparable']+=tracks_exact_grid_change is not None;group['tracks_reference_change']+=tracks_exact_grid_change is True
        group['equals_queried_prior']+=equals_new_queried_prior is True;group['equals_swapped_prior']+=equals_new_swapped_prior is True
        rows.append(dict(model=r['model'],seed=r['seed'],state=r['state'],query=r['query'],dispatch_id=i,baseline_dispatch_id=b,
            old=x,new=y,paired_qualified=paired,raw_answer_byte_equal=same_raw,mode_equal=same_mode,required_match_equal=same_exact,numeric_equal=same_numeric,delta_abs_grid=delta,old_reference_grid=oldref,new_reference_grid=newref,reference_grid_delta=delta_ref,numeric_delta=delta_num,tracks_exact_grid_change=tracks_exact_grid_change,equals_new_queried_prior=equals_new_queried_prior,equals_new_swapped_prior=equals_new_swapped_prior,equals_new_swapped_reference=equals_new_swapped_reference))
    return dict(groups={g:dict(v) for g,v in groups.items()},rows=rows,old_pair_patterns=paired_patterns(rows,"old"),new_pair_patterns=paired_patterns(rows,"new"),new_state_summary=summarize(p,k,new),scientific_acceptance=False,independence_claimed=False,imputed=False)
def export(root):
    require(PRE!='PENDING_PLAN_COMMIT','preregistration commit not pinned')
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
    return dict(schema='methodology_b49_prior_value_receipt_v1',pre_inference_commit=PRE,plan_sha256=m['plan_sha256'],key_sha256=m['key_sha256'],baseline_sha256=PREVIOUS_SHA,runs=runs,summary=comparison(p,k,old,obs),scientific_acceptance=False,model_training=False)
def replay(d):
    require(PRE!='PENDING_PLAN_COMMIT','preregistration commit not pinned')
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