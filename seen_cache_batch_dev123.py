"""Dev123 isolated current-source batch audit; caches immutable validators only."""
from pathlib import Path
import sys,subprocess,time
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint as old_fingerprint,cached_validators,unknown,packet_candidate
import source_screen_dev97 as pre
import source_screen_dev122 as current
import nara_fy24_source_dev97 as nara
import treasury_mts_source_dev120 as treasury
R=Path(__file__).resolve().parent
SELF=Path(__file__).resolve()
EXTERNAL=('usgs_mcs2025_lithium_candidate.pdf','loc_general_info_candidate_20261223.html','loc_informacion_general_candidate_20261223.html','eia_us_electricity_profile_2024_candidate_20261223.html','eia_us_electricity_profile_2024_candidate_20261223.meta.json','nara_fy2024_performance_candidate_20261223.pdf','nara_privacy_use_policy_20261223.html',treasury.PDF,treasury.META,treasury.PNG)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def fingerprint():
    return dict(tracked=old_fingerprint(),external={p:sha((R.parent/p).read_bytes()) for p in EXTERNAL})
def validate_cases(cases):
    require(type(cases) is list and cases,'missing cases')
    require(all(type(x) is dict and set(x)=={'name','stage','candidate'} and type(x['name']) is str and x['name'] and x['stage'] in ('pre_reservation','current') and type(x['candidate']) is dict for x in cases),'case schema')
    require(len({x['name'] for x in cases})==len(cases),'duplicate names')
def worker(request):
    require(set(request)=={'cases','fingerprint','worker_sha256'},'request schema')
    validate_cases(request['cases']);require(sha(SELF.read_bytes())==request['worker_sha256'],'worker pin')
    before=fingerprint();require(before==request['fingerprint'],'parent/worker drift')
    t=time.monotonic();rows=[]
    with cached_validators() as stats:
        for x in request['cases']:
            z=(pre.screen if x['stage']=='pre_reservation' else current.screen)(x['candidate'])
            require(z['admitted'] is False and z['independence_verified'] is False,'no admission')
            rows.append(dict(name=x['name'],stage=x['stage'],result=z))
    after=fingerprint();require(before==after,'artifact changed during worker')
    return dict(schema='v36_dev123_current_batch_worker_v1',before=before,after=after,worker_sha256=request['worker_sha256'],results=rows,stats=stats,seconds=round(time.monotonic()-t,3),independence_verified=False,admitted=False)
def isolated(cases,timeout=240):
    validate_cases(cases);before=fingerprint();d=dict(cases=cases,fingerprint=before,worker_sha256=sha(SELF.read_bytes()))
    p=subprocess.run([sys.executable,'-B',str(SELF),'--worker'],input=canonical(d),capture_output=True,timeout=timeout,cwd=R)
    require(p.returncode==0,'isolated worker failed; no result')
    z=strict_json(p.stdout);require(z['before']==before and z['after']==before and fingerprint()==before,'parent/worker fingerprint drift')
    require(z['worker_sha256']==d['worker_sha256'] and [(x['name'],x['stage']) for x in z['results']]==[(x['name'],x['stage']) for x in cases],'response binding')
    require(z['admitted'] is False and z['independence_verified'] is False and all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in z['results']),'response policy')
    return z
def cases():
    return [
        dict(name='treasury_before',stage='pre_reservation',candidate=treasury.candidate()),
        dict(name='treasury_after',stage='current',candidate=treasury.candidate()),
        dict(name='nara_known',stage='current',candidate=nara.candidate()),
        dict(name='c46_known',stage='current',candidate=packet_candidate()),
        dict(name='unknown',stage='current',candidate=unknown()),
    ]
def actual():
    d=isolated(cases())
    expected=current.verify_screen()['prior_result'];z={r['name']:r['result'] for r in d['results']}
    require(z['treasury_before']==expected,'cached Treasury differs from actual uncached receipt')
    require(z['treasury_after']['excluded'] and treasury.ROOT in z['treasury_after']['direct_collisions'],'new Treasury reservation missing')
    require(z['nara_known']['excluded'] and nara.ROOT in z['nara_known']['direct_collisions'],'NARA reservation missing')
    require(z['c46_known']['excluded'] and 'fictional_filter_crack_c46' in z['c46_known']['direct_collisions'],'old complete packet missing')
    require(z['unknown']==expected,'unknown changed')
    require(all(x['computed']==1 for x in d['stats'].values()),'fresh worker verification')
    wrong=unknown();wrong['lineage_reviewed']=False
    try:isolated([dict(name='invalid',stage='current',candidate=wrong)])
    except ValueError as ex:require(str(ex)=='isolated worker failed; no result','unexpected failure')
    else:raise ValueError('invalid candidate unexpectedly returned result')
    return dict(schema='v36_dev123_current_batch_audit_v1',worker=d,actual_uncached_treasury_sha256=current.PIN,actual_uncached_treasury_exact_match=True,failed_closed_invalid=True,scope='isolated same-process cache, immutable validators only; no persistent cache or scientific independence',scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:
        sys.stdout.buffer.write(canonical(worker(strict_json(sys.stdin.buffer.read()))))
    elif len(sys.argv)==1:print(canonical(actual()).decode())
    else:raise ValueError('invalid arguments')
