"""A019 raw transport receipts: completed 1.7B arm, resource-stopped 8B arm."""
from pathlib import Path
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_report_identification_dev45_receipt import read,wire,unwire,require,parse
from a019_loc_bilingual_local_plan import load,MODELS,SOURCE_PIN,SCREEN_PIN
OUT=BASE/'evidence/v36_a019_loc_bilingual_actual_transport.json'
RUNNER_PIN='88a998b4f7b3fd43f56533131529435f0d02760ddc461626b8210b4c39c509ba'
MODEL_SHA={'1.7b':'d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5','8b':'a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b'}
PRELOAD={'1.7b':5*2**30,'8b':int(8.5*2**30)}
CUTOFF=int(2.5*2**30)
BIN_SHA='8f3d4c007ce18d85ceb1258030510c4270a4a6d4cc6273a29ac348d4a580f9a9'
HELPER_SHA='9bdac763734d7e218f57823bdae88844be2aa1aa59ff23eea671cf4adf387817'
RUNTIME='version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64'
def inputs():
    p,k,m,s=load()
    require(sha((BASE/'run_a019_loc_bilingual_windows.py').read_bytes())==RUNNER_PIN,'runner pin')
    return p,m
def projection(p,tag):
    return [dict(label=x['label'],dispatch_id=x['dispatch_id'],payload=x['payload']) for x in p if x['model']==tag]
def validate_meta(meta,tag,m):
    require(meta['kind']=='a019loc' and meta['model']==tag and meta['planned']==6 and meta['model_sha256']==MODEL_SHA[tag],'model')
    require(meta['fixture_sha256']==m['plan_sha256'] and meta['runner_sha256']==RUNNER_PIN and meta['prior_screen_sha256']==SCREEN_PIN and meta['source_sha256']==SOURCE_PIN,'pins')
    require(meta['runtime']==RUNTIME and meta['binary_sha256']==BIN_SHA and meta['helper_sha256']==HELPER_SHA and meta['host_preload_min']==PRELOAD[tag] and meta['host_cutoff']==CUTOFF,'runtime or guard')
    require(meta['host_preload_bytes']>=PRELOAD[tag] and meta['gpu_preload']['free_mib']>=5400 and meta['gpu_preload']['utilization_percent']<=5 and meta['gpu_preload']['temperature_c']<=70,'preflight')
    require(meta['human_ground_truth'] is False and meta['acceptance_claimed'] is False,'scope')
    a=meta['command'];require(a[0].endswith('llama-server.exe') and a[2].endswith('Qwen3-'+('1.7B' if tag=='1.7b' else '8B')+'-Q4_K_M.gguf'),'model command')
    require(a[1:] == ['-m',a[2],'--alias',MODELS[tag],'--offline','--host','127.0.0.1','--port','17861','--no-ui','--no-warmup','-ngl','0','-c','2048','-np','1','-t','4','-tb','4','-b','2048','-ub','512','--seed','42','--reasoning','off','--reasoning-format','none','--no-cache-prompt','--cache-ram','0'],'settings')
def replay(d):
    p,m=inputs();require(d['plan_sha256']==m['plan_sha256'] and d['planned']==12,'plan pin')
    runs={r['model']:r for r in d['runs']};require(len(runs)==len(d['runs'])==2 and set(runs)==set(MODELS),'run census')
    obs=valid=0
    for tag in MODELS:
        q=projection(p,tag);r=runs[tag];meta=r['metadata'];validate_meta(meta,tag,m)
        report=strict_json(unwire(r['raw_report']));require(report==r['report'],'report raw')
        require(report['planned']==6 and report['observed']==len(report['rows'])==len(r['rows'])<=6,'report row counts')
        require(report['not_observed']==[x['label'] for x in q[len(r['rows']):]],'missing order')
        require(r['missing']==[x['dispatch_id'] for x in q[len(r['rows']):]],'missing ids')
        if tag=='1.7b':require(report['observed']==6 and not report['technical_stop'] and not report['resource_guard'] and report['error'] is None and report['min_host_bytes']>=CUTOFF,'qualified completed arm')
        else:require(report['observed']==0 and report['technical_stop'] and report['resource_guard'] and report['min_host_bytes']<CUTOFF,'resource-stopped arm')
        for x,z,o in zip(q[:len(r['rows'])],r['rows'],report['rows'],strict=True):
            i=x['dispatch_id'];require(z['dispatch_id']==i and z['request']==x['payload'] and z['observation']==o and o['dispatch_id']==i and o['label']==x['label'],'request binding')
            raw=unwire(z['raw_http']) if z['raw_http'] else None
            if z['http_error']:unwire(z['http_error'])
            a=parse(x,o,raw);require(a==z['parsed'],'raw parse')
            if a['status']=='ok':
                j=strict_json(raw);v=o['details']['view'];require(o['details']['usage']==j['usage'] and o['details']['timings']==j['timings'] and o['raw_text'][v['body_start']:]==v['answer_body'] and not v['reasoning_leak'] and not v['malformed_or_embedded_think'],'wire/answer projection')
                valid+=1
            obs+=1
    require(d['observed']==obs==6 and d['qualified_transport']==valid==6 and d['missing']==12-obs==6,'receipt counts')
    require(all(d[k] is False for k in ('scientific_acceptance','model_training','human_gold','external_reviewed','comparison_complete')),'scope')
    return d
def collect(root=BASE.parent):
    p,m=inputs();runs=[]
    for tag in MODELS:
        dirs=list(root.glob(f'probe-a019loc-{tag}-*'));require(len(dirs)==1,'unique run')
        a=dirs[0];meta=read(a/'metadata.json');q=projection(p,tag)
        require(read(a/'plan.json')==q,'plan binding');validate_meta(meta,tag,m)
        report_bytes=(a/'report.json').read_bytes();report=strict_json(report_bytes);seen=report['rows'];rows=[]
        for x,o in zip(q[:len(seen)],seen,strict=True):
            i=x['dispatch_id'];require(o==read(a/(i+'-result.json')) and i==o['dispatch_id'],'observed binding')
            f=a/(i+'-http.json');raw=f.read_bytes() if f.exists() else None
            e=a/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
            rows.append(dict(dispatch_id=i,request=x['payload'],observation=o,raw_http=wire(raw) if raw is not None else None,http_error=wire(err) if err is not None else None,parsed=parse(x,o,raw)))
        runs.append(dict(model=tag,directory=a.name,metadata=dict(meta,command=[v.replace(str(root),'<workspace>') for v in meta['command']]),report=report,raw_report=wire(report_bytes),rows=rows,missing=[x['dispatch_id'] for x in q[len(rows):]],server_log_sha256=sha((a/'server.log').read_bytes())))
    obs=sum(len(r['rows']) for r in runs);valid=sum(z['parsed']['status']=='ok' for r in runs for z in r['rows'])
    return replay(dict(schema='a019_local_transport_v1',plan_sha256=m['plan_sha256'],planned=12,observed=obs,qualified_transport=valid,missing=12-obs,runs=runs,scientific_acceptance=False,model_training=False,human_gold=False,external_reviewed=False,comparison_complete=False))
if __name__=='__main__':
    d=collect();raw=canonical(d);OUT.open('xb').write(raw);print(sha(raw),d['observed'],d['qualified_transport'],d['missing'])
