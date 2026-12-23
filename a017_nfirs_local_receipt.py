"""A017 local-only receipt; preserve raw response and partial/missing separately."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from b_report_identification_dev45_receipt import read,wire,unwire,require,parse
from a017_nfirs_local_plan import BASE,load,MODELS,path
from a017_nfirs_source_candidate import PATH as SOURCE
PLAN_PIN='a920954155b2a54d44c8fe9d193feab6e21ffdc5a08c9988b756a06f6f807ae6'
RUNNER_PIN='a50784c1a579edcd52e5807c956f8d8bbdd137e6f5043057fd2efef68c24a7a6'
PRIOR=BASE/'evidence/v36_a017_nfirs_prior_screen.json'
RECEIPT=path('transport_receipt')
MODEL_SHA={'1.7b':'d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5','8b':'a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b'}
def inputs():
    p,k,m=load();s=read(PRIOR)
    require(sha((BASE/'run_a017_nfirs_windows.py').read_bytes())==RUNNER_PIN and m['plan_sha256']==PLAN_PIN,'runner or plan pin')
    require(s['candidate_sha256']==sha(SOURCE.read_bytes()) and s['excluded'] is False and s['admitted'] is False and s['independence_verified'] is False,'prior scope')
    old=read(BASE/'evidence/v36_a014_bea_scope_transport_receipt_2026-12-23.json')['metadata']
    return p,m,old
def expected(projected,meta,tag,baseline):
    require(meta['kind']=='a017nfirs' and meta['model']==tag and meta['planned']==6 and meta['model_sha256']==MODEL_SHA[tag],'model or roster')
    require(meta['fixture_sha256']==PLAN_PIN and meta['runner_sha256']==RUNNER_PIN and meta['prior_screen_sha256']==sha(PRIOR.read_bytes()),'plan/prior pin')
    require(meta['runtime']==baseline[tag]['runtime'] and meta['command']==baseline[tag]['command'],'runtime drift')
def replay(d):
    p,m,baseline=inputs();require(d['plan_sha256']==PLAN_PIN and d['prior_screen_sha256']==sha(PRIOR.read_bytes()) and d['planned']==12,'receipt pin')
    runs={r['model']:r for r in d['runs']};require(len(runs)==len(d['runs']) and set(runs)<=set(MODELS),'run census')
    obs=valid=0
    for tag in MODELS:
        q=[dict(label=x['label'],dispatch_id=x['dispatch_id'],payload=x['payload']) for x in p if x['model']==tag]
        r=runs.get(tag)
        if r is None:continue
        expected(q,r['metadata'],tag,baseline);require(r['planned']==6 and len(r['rows'])<=6,'run count')
        require([x['dispatch_id'] for x in r['rows']]==[x['dispatch_id'] for x in q[:len(r['rows'])]],'run prefix')
        require(r['missing']==[x['dispatch_id'] for x in q[len(r['rows']):]],'missing roster')
        for x,z in zip(q,r['rows']):
            require(z['request']==x['payload'] and z['observation']['dispatch_id']==x['dispatch_id'] and z['observation']['label']==x['label'],'request binding')
            raw=unwire(z['raw_http']) if z['raw_http'] else None
            if z['http_error']:unwire(z['http_error'])
            a=parse(x,z['observation'],raw);require(a==z['parsed'],'raw parse')
            if a['status']=='ok':
                j=strict_json(raw);o=z['observation'];v=o['details']['view']
                require(o['details']['usage']==j['usage'] and o['details']['timings']==j['timings'] and o['raw_text'][v['body_start']:]==v['answer_body'] and not v['reasoning_leak'] and not v['malformed_or_embedded_think'],'wire/answer projection')
                valid+=1
            obs+=1
    require(d['observed']==obs and d['qualified_transport']==valid and d['missing']==12-obs,'receipt counts')
    require(all(d[k] is False for k in ('scientific_acceptance','model_training','human_gold','external_reviewed')),'scope')
    return d
def collect():
    p,m,baseline=inputs();runs=[]
    for tag in MODELS:
        dirs=list(BASE.parent.glob(f'probe-a017nfirs-{tag}-*'));require(len(dirs)<=1,'duplicate')
        if not dirs:continue
        root=dirs[0];meta=read(root/'metadata.json');q=[dict(label=x['label'],dispatch_id=x['dispatch_id'],payload=x['payload']) for x in p if x['model']==tag]
        expected(q,meta,tag,baseline);require(read(root/'plan.json')==q,'plan binding')
        report=read(root/'report.json') if (root/'report.json').exists() else None
        if report:
            observed=report['rows'];require(report['observed']==len(observed)<=6 and report['planned']==6 and report['not_observed']==[x['label'] for x in q[len(observed):]],'report counts')
            require(bool(report['technical_stop'])==bool(observed and observed[-1]['details']['technical_flags']),'technical stop status')
        else:
            observed=[]
            for x in q:
                f=root/(x['dispatch_id']+'-result.json')
                if not f.exists():break
                observed.append(read(f))
        rows=[]
        for x,o in zip(q,observed):
            i=x['dispatch_id'];require(o==read(root/(i+'-result.json')) and i==o['dispatch_id'],'observed binding')
            f=root/(i+'-http.json');raw=f.read_bytes() if f.exists() else None
            e=root/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
            rows.append(dict(dispatch_id=i,request=x['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,http_error=wire(err) if err is not None else None,parsed=parse(x,o,raw)))
        runs.append(dict(model=tag,directory=root.name,metadata=meta,planned=6,report_complete=report is not None,technical_stop=report['technical_stop'] if report else None,rows=rows,missing=[x['dispatch_id'] for x in q[len(rows):]],server_log_sha256=sha((root/'server.log').read_bytes()) if (root/'server.log').exists() else None))
    observed=sum(len(x['rows']) for x in runs);qualified=sum(x['parsed']['status']=='ok' for r in runs for x in r['rows'])
    return replay(dict(schema='a017_local_transport_v1',plan_sha256=PLAN_PIN,prior_screen_sha256=sha(PRIOR.read_bytes()),planned=12,observed=observed,qualified_transport=qualified,missing=12-observed,runs=runs,scientific_acceptance=False,model_training=False,human_gold=False,external_reviewed=False))
if __name__=='__main__':
    d=collect();raw=canonical(d);RECEIPT.open('xb').write(raw);print(sha(raw),d['observed'],d['qualified_transport'],d['missing'])
