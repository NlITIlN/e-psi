"""Prospective subprocess-only immutable audit. No production admission or persistent cache."""
import sys,subprocess,time
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint,cached_validators,unknown,packet_candidate
from c_blind_packet_containment_dev56 import screen,candidate
BASE=Path(__file__).parent
SELF=Path(__file__).resolve()
OUT=BASE/'evidence/v36_seen_cache_isolated_dev57.json'

def require(ok,msg):
    if not ok:raise ValueError(msg)

def validate_cases(cases):
    require(isinstance(cases,list) and cases,'missing cases')
    require(all(isinstance(x,dict) and set(x)=={'name','candidate'} and isinstance(x['name'],str) and x['name'] and isinstance(x['candidate'],dict) for x in cases),'case schema')
    require(len({x['name'] for x in cases})==len(cases),'duplicate names')

def worker(d):
    require(set(d)=={'cases','fingerprint','worker_sha256'},'request schema')
    validate_cases(d['cases']);require(sha(SELF.read_bytes())==d['worker_sha256'],'worker pin')
    before=fingerprint();require(before==d['fingerprint'],'parent/child input drift')
    t=time.monotonic();rows=[]
    with cached_validators() as stats:
        for item in d['cases']:
            y=screen(item['candidate']);require(y['admitted'] is False and y['independence_verified'] is False,'no admission')
            rows.append(dict(name=item['name'],result=y))
    after=fingerprint();require(before==after,'artifact changed during worker')
    return dict(schema='v36_isolated_cache_dev57_v1',before=before,after=after,worker_sha256=d['worker_sha256'],results=rows,stats=stats,seconds=time.monotonic()-t,independence_verified=False,admitted=False)

def isolated(cases,timeout=120):
    validate_cases(cases);before=fingerprint();d=dict(cases=cases,fingerprint=before,worker_sha256=sha(SELF.read_bytes()))
    p=subprocess.run([sys.executable,'-B',str(SELF),'--worker'],input=canonical(d),capture_output=True,timeout=timeout,cwd=BASE)
    require(p.returncode==0,'isolated worker failed; no result')
    z=strict_json(p.stdout);require(z['before']==before and z['after']==before and fingerprint()==before,'parent/worker fingerprint drift')
    require(z['worker_sha256']==d['worker_sha256'] and [x['name'] for x in z['results']]==[x['name'] for x in cases],'response binding')
    require(z['admitted'] is False and z['independence_verified'] is False and all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in z['results']),'response policy')
    return z

def cases():return [dict(name='wrapped',candidate=candidate()),dict(name='original',candidate=packet_candidate()),dict(name='unknown',candidate=unknown())]

def actual():
    from concurrent.futures import ThreadPoolExecutor
    q=cases();uncached=strict_json((BASE/'evidence/v36_dev56_wrapper_uncached_result.json').read_bytes())
    # Separate worker processes; no global alias patch is used in the caller.
    with ThreadPoolExecutor(2) as pool:a,b=list(pool.map(isolated,[q,q]))
    expected=[uncached['new'],uncached['new'],dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False)]
    require(a['results']==b['results'] and [x['result'] for x in a['results']]==expected,'worker result discrepancy')
    require(a['before']==b['before'] and all(s['computed']==1 for x in (a,b) for s in x['stats'].values()),'fresh worker verification')
    # fail-closed invalid candidate in another fresh subprocess, no partial response.
    wrong=unknown();wrong['lineage_reviewed']=False
    try:isolated([dict(name='invalid',candidate=wrong)])
    except ValueError as ex:require(str(ex)=='isolated worker failed; no result','unexpected failure')
    else:raise ValueError('invalid candidate unexpectedly returned result')
    return dict(schema='v36_isolated_cache_actual_dev57_v1',workers=[a,b],failed_closed_invalid=True,scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:
        q=strict_json(sys.stdin.buffer.read());sys.stdout.buffer.write(canonical(worker(q)))
    elif len(sys.argv)==1:
        d=actual();b=canonical(d);OUT.open('xb').write(b);print(sha(b),[x['seconds'] for x in d['workers']],flush=True)
    else:raise ValueError('invalid arguments')
