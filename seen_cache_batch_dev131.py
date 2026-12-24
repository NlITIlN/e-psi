"""Dev131 prospective isolated current-chain batch; caches historical immutable validators only."""
from pathlib import Path
import subprocess,sys,time
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint as old_fingerprint,cached_validators,unknown,packet_candidate
from seen_cache_batch_dev123 import EXTERNAL as OLD,validate_cases,require
import source_screen_dev127 as current
import treasury_mts_source_dev120 as t
import nlm_authors_source_dev126 as n
import fda_activity_source_dev130 as f
R=Path(__file__).resolve().parent
SELF=Path(__file__).resolve()
EXTERNAL=OLD+(n.SOURCE,n.REDIRECT,n.POLICY_FILE,n.META,n.POLICY_META,f.SOURCE,f.POLICY_FILE,f.META)
def fingerprint():
    return dict(tracked=old_fingerprint(),external={p:sha((R.parent/p).read_bytes()) for p in EXTERNAL})
def validate(cases):
    validate_cases(cases)
    require(all(x['stage']=='current' for x in cases),'current stage only')
def worker(request):
    require(set(request)=={'cases','fingerprint','worker_sha256'},'request schema')
    validate(request['cases']);require(sha(SELF.read_bytes())==request['worker_sha256'],'worker pin')
    before=fingerprint();require(before==request['fingerprint'],'parent worker drift')
    tic=time.monotonic();rows=[]
    with cached_validators() as stats:
        for x in request['cases']:
            z=current.screen(x['candidate'])
            require(z['admitted'] is False and z['independence_verified'] is False,'no admission')
            rows.append(dict(name=x['name'],stage=x['stage'],result=z))
    after=fingerprint();require(before==after,'artifact changed during worker')
    return dict(schema='v36_dev131_current_worker_v1',before=before,after=after,worker_sha256=request['worker_sha256'],results=rows,stats=stats,seconds=round(time.monotonic()-tic,3),independence_verified=False,admitted=False)
def isolated(cases,timeout=240):
    validate(cases);before=fingerprint();d=dict(cases=cases,fingerprint=before,worker_sha256=sha(SELF.read_bytes()))
    p=subprocess.run([sys.executable,'-B',str(SELF),'--worker'],input=canonical(d),capture_output=True,timeout=timeout,cwd=R)
    require(p.returncode==0 and p.stderr==b'','isolated worker failed; no result')
    z=strict_json(p.stdout);require(z['before']==before and z['after']==before and fingerprint()==before,'parent/worker fingerprint drift')
    require(z['worker_sha256']==d['worker_sha256'] and [(x['name'],x['stage']) for x in z['results']]==[(x['name'],x['stage']) for x in cases],'response binding')
    require(z['admitted'] is False and z['independence_verified'] is False and all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in z['results']),'response policy')
    return z
def cases():
    return [dict(name=name,stage='current',candidate=c) for name,c in
        [('fda_candidate',f.candidate()),('nlm_known_control',n.candidate()),('treasury_known_control',t.candidate()),('c46_known_control',packet_candidate()),('unknown_control',unknown())]]
def actual():
    d=isolated(cases());z={r['name']:r['result'] for r in d['results']}
    require(z['treasury_known_control']==current.verify_screen()['worker']['results'][1]['result'],'Treasury control mismatch')
    require(z['nlm_known_control']['excluded'] and n.ROOT in z['nlm_known_control']['direct_collisions'],'NLM reservation missing')
    require(z['c46_known_control']['excluded'] and 'fictional_filter_crack_c46' in z['c46_known_control']['direct_collisions'],'historical complete packet missing')
    require(z['unknown_control']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'unknown changed')
    require(all(x['computed']==1 for x in d['stats'].values()),'fresh worker verification')
    candidate_hash=sha((R/'evidence/v36_dev130_fda_source_candidate.json').read_bytes())
    require(strict_json((R/'evidence/v36_dev130_fda_source_candidate.json').read_bytes())['candidate']==f.candidate(),'candidate binding')
    return dict(schema='v36_dev131_fda_actual_screen_v1',candidate_sha256=candidate_hash,worker=d,controls_verified=True,scope='same-host current Dev127 historical filter; no match never proves independence; no cached candidate results',scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:sys.stdout.buffer.write(canonical(worker(strict_json(sys.stdin.buffer.read()))))
    elif len(sys.argv)==1:print(canonical(actual()).decode())
    else:raise ValueError('invalid arguments')
