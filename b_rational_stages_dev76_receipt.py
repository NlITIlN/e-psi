"""Dev76 exact rational receipt; raw HTTP evidence authoritative, no pooled gate."""
import base64,re
from fractions import Fraction as F
from collections import Counter
from b_runner_dev01 import BASE,canonical,sha,strict_json,from_http
import b_rational_stages_dev76_plan as p
OUT=p.path('actual')
RUNNER=BASE/'run_b_rational_stages_dev76_windows.py'
RAT=re.compile(r'Fraction: ([0-9]+)/([1-9][0-9]*)')
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(path):return strict_json(path.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def unwire(w):
    b=base64.b64decode(w['base64'],validate=True);require(sha(b)==w['sha256'],'wire digest');return b
def projection(rows):
    return [dict(label=r['root']+':'+r['case']+':'+r['arm'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in rows]
def parse_raw(raw):
    if not isinstance(raw,str):return None
    lead=re.match(r'\A[ \t\r\n]*<think>(.*?)</think>',raw,flags=re.DOTALL)
    if lead and lead.group(1).strip():return None
    s=(raw[lead.end():] if lead else raw).strip()
    if s=='Insufficient information':return dict(kind='abstain',value=None,reduced=None,body=s)
    m=RAT.fullmatch(s)
    if not m:return None
    f=F(int(m[1]),int(m[2]))
    return dict(kind='numeric',value=p.ratio(f),reduced=(s=='Fraction: '+p.ratio(f)),body=s)
def grade_one(obs,key):
    if obs is None or obs.get('status')!='ok':
        return dict(kind=None,value=None,reduced=None,mode_match=None,value_match=None,strict_match=None,abs_error=None,unresolved=True,reason='missing' if obs is None else obs.get('reason') or 'technical_error')
    x=parse_raw(obs.get('text'))
    if x is None:
        return dict(kind=None,value=None,reduced=None,mode_match=None,value_match=None,strict_match=None,abs_error=None,unresolved=True,reason='invalid_rational_contract')
    expected=key['exact'];numeric=x['kind']=='numeric'
    want_numeric=expected is not None
    mode=numeric==want_numeric
    eq=(F(x['value'])==F(expected)) if numeric and want_numeric else None
    err=p.ratio(abs(F(x['value'])-F(expected))) if numeric and want_numeric else None
    return dict(**{k:x[k] for k in ('kind','value','reduced')},mode_match=mode,value_match=eq,strict_match=mode and (eq if want_numeric else True),abs_error=err,unresolved=False,reason=None)
def summarize(rows,keys,obs):
    key={x['dispatch_id']:x for x in keys};require(set(obs)<=set(key),'unexpected observation')
    results=[];by_arm={}
    for row in rows:
        i=row['dispatch_id'];g=grade_one(obs.get(i),key[i])
        result=dict(dispatch_id=i,case=row['case'],arm=row['arm'],expected=key[i]['exact'],**g)
        results.append(result)
        c=by_arm.setdefault(row['arm'],Counter())
        c.update(planned=1,observed=int(i in obs),qualified=int(not g['unresolved']),unresolved=int(g['unresolved']),strict=int(g['strict_match'] is True),correct_mode=int(g['mode_match'] is True),numeric=int(g['kind']=='numeric'),reduced=int(g['reduced'] is True))
    return dict(rows=results,by_arm={k:dict(v) for k,v in by_arm.items()},planned=len(rows),observed=len(obs),qualified=sum(not r['unresolved'] for r in results),unresolved=sum(r['unresolved'] for r in results),scientific_acceptance=False,independence_claimed=False,imputed=False,operational_gate=None)
def observation(q,o,raw):
    i=q['dispatch_id']
    if raw is None:
        require(o['status']!='ok','missing success wire')
        return dict(case_id=i,status='technical_error',text=o['raw_text'],reason=o['status'])
    parsed=from_http(dict(case_id=i,payload=q['payload']),raw)
    msg=strict_json(raw)['choices'][0]['message']
    require(parsed['text']==o['raw_text'],'raw body binding')
    if msg.get('reasoning_content') or o['details']['technical_flags'] or o['status']!='ok':
        parsed=dict(parsed,status='technical_error',reason='runner_flag_or_reasoning')
    return parsed
def validate_run(run,rows,keys,m):
    meta=run['metadata'];report=run['report'];expected=projection(rows)
    require(meta['model']=='14b' and meta['kind']=='b76stage' and meta['runner_sha256']==sha(RUNNER.read_bytes()) and meta['fixture_sha256']==m['plan_sha256'] and meta['planned']==30,'metadata')
    require(meta['grammar']==p.GRAMMAR and meta['acceptance_claimed'] is False and meta['model_sha256']==p.ARTIFACTS['14b']['sha256'] and meta['runtime_sha256']==p.RUNTIME['binary_sha256'],'grammar or scope')
    require(meta['runtime']==p.RUNTIME['version'],'runtime version')
    g=meta['gpu_preload'];require(meta['host_preload_bytes']>=p.GUARDS['host_preload_bytes'] and g['free_mib']>=p.GUARDS['gpu_preload_mib'] and g['temperature_c']<=p.GUARDS['temperature_preload_c'] and g['utilization_percent']<=p.GUARDS['max_gpu_utilization_preload'],'preflight')
    observed=report['rows'];captures=run['rows']
    require(report['planned']==30 and report['observed']==len(observed)==len(captures)<=30,'count')
    require(report['not_observed']==[x['label'] for x in expected[len(observed):]],'missing order')
    obs={}
    for q,o,z in zip(expected[:len(observed)],observed,captures,strict=True):
        i=q['dispatch_id'];require(o['dispatch_id']==z['dispatch_id']==i and o['label']==q['label'] and i not in obs and o==z['record'],'row identity/record')
        raw=unwire(z['wire']) if z['wire'] is not None else None
        if z.get('error_wire') is not None:unwire(z['error_wire'])
        obs[i]=observation(q,o,raw)
    result=summarize(rows,keys,obs)
    result['run_completed']=report['observed']==30 and not report['technical_stop'] and not report['resource_guard'] and report['error'] is None
    if result['run_completed']:
        require(report['min_host_bytes']>=p.GUARDS['host_cutoff_bytes'] and report['min_gpu_mib']>=p.GUARDS['gpu_cutoff_mib'] and report['max_gpu_temperature_c']<p.GUARDS['temperature_cutoff_c'],'actual resource guard')
    return result
def collect(root):
    rows,keys,m,s=p.load();dirs=list(root.glob('probe-b76stage-14b-*'));require(len(dirs)==1,'one run folder required')
    d=dirs[0];meta=read(d/'metadata.json');report=read(d/'report.json')
    expected=projection(rows);require(read(d/'plan.json')==expected,'plan binding')
    captures=[]
    for q,o in zip(expected,report['rows']):
        i=q['dispatch_id'];require(o==read(d/(i+'-result.json')),'row data')
        path=d/(i+'-http.json');raw=path.read_bytes() if path.exists() else None
        err=d/(i+'-http-error.bin');error=err.read_bytes() if err.exists() else None
        captures.append(dict(dispatch_id=i,record=o,wire=wire(raw) if raw is not None else None,error_wire=wire(error) if error is not None else None))
    run=dict(metadata=dict(meta,command=[a.replace(str(root),'<workspace>') for a in meta['command']]),report=report,rows=captures)
    result=validate_run(run,rows,keys,m)
    return dict(schema='v36_b76_rational_stages_actual_v1',parent_actual_sha256=p.PARENT_ACTUAL_SHA,manifest_sha256=sha(p.path('manifest').read_bytes()),runner_sha256=sha(RUNNER.read_bytes()),run=run,summary=result,scientific_acceptance=False,independence_claimed=False,model_training=False)
if __name__=='__main__':
    raw=canonical(collect(BASE.parent));OUT.open('xb').write(raw);print(sha(raw))
