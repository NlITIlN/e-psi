"""Dev134 prospective isolated current-chain batch; source upgrade, no new independent root."""
from pathlib import Path
import subprocess,sys,time
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint as old_fingerprint,cached_validators,unknown,packet_candidate
from seen_cache_batch_dev131 import EXTERNAL as OLD,validate
from seen_cache_batch_dev123 import require
import source_screen_dev132 as current
import treasury_mts_source_dev120 as t
import nlm_authors_source_dev126 as n
import fda_activity_source_dev130 as f
import ftc_hsr_source_dev133 as ft
R=Path(__file__).resolve().parent
SELF=Path(__file__).resolve()
EXTERNAL=OLD+(ft.SOURCE,ft.DICT,ft.POLICY_FILE,ft.META)
def fingerprint():
    return dict(tracked=old_fingerprint(),external={p:sha((R.parent/p).read_bytes()) for p in EXTERNAL})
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
    return dict(schema='v36_dev134_current_worker_v1',before=before,after=after,worker_sha256=request['worker_sha256'],results=rows,stats=stats,seconds=round(time.monotonic()-tic,3),independence_verified=False,admitted=False)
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
        [('ftc_source_upgrade',ft.candidate()),('fda_known_control',f.candidate()),('nlm_known_control',n.candidate()),('treasury_known_control',t.candidate()),('unknown_control',unknown())]]
def actual():
    d=isolated(cases());z={r['name']:r['result'] for r in d['results']}
    for name,root in [('ftc_source_upgrade',ft.ROOT),('fda_known_control',f.ROOT),('nlm_known_control',n.ROOT),('treasury_known_control',t.ROOT)]:
        require(z[name]==dict(admitted=False,direct_collisions=[root],excluded=True,independence_verified=False,linked_collisions=[]),'known reservation mismatch '+name)
    require(z['unknown_control']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'unknown changed')
    require(all(x['computed']==1 for x in d['stats'].values()),'fresh worker verification')
    candidate_hash=sha((R/'evidence/v36_dev133_ftc_source_candidate.json').read_bytes())
    require(strict_json((R/'evidence/v36_dev133_ftc_source_candidate.json').read_bytes())['candidate']==ft.candidate(),'candidate binding')
    return dict(schema='v36_dev134_ftc_actual_screen_v1',candidate_sha256=candidate_hash,worker=d,controls_verified=True,scope='same-host current Dev132 historical filter; existing discovery root excluded as expected; no cached candidate results',scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:sys.stdout.buffer.write(canonical(worker(strict_json(sys.stdin.buffer.read()))))
    elif len(sys.argv)==1:print(canonical(actual()).decode())
    else:raise ValueError('invalid arguments')
