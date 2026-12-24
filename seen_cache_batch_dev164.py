"""Dev164 prospective isolated screen for two European aggregate candidates."""
from pathlib import Path
import subprocess,sys,time
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint as old_fingerprint,cached_validators,unknown
from seen_cache_batch_dev153 import EXTERNAL as OLD,validate,require,candidates as previous_candidates
import source_screen_dev161 as current
from european_aggregate_intake_dev163 import audit,PINS
R=Path(__file__).resolve().parent;SELF=Path(__file__).resolve()
EXTERNAL=OLD+tuple(PINS)+('dev163_source_retrieval_20261224.meta.json','dev161_source_retrieval_20261224.meta.json')
RECEIPT=R/'evidence/v36_dev163_european_aggregate_intake.json'
PIN='4ffaf043415f69af54420d02b0e60b17e888f56f93bca4f76c92bd290d3abe78'
def candidates():
    require(sha(RECEIPT.read_bytes())==PIN and strict_json(RECEIPT.read_bytes())==strict_json(canonical(audit())),'source receipt pin/replay')
    return [dict(root='uk_dft_gb_road_traffic_estimates_series',aliases=['Road traffic estimates in Great Britain 2025','DfT annual road traffic vehicle miles'],source_urls=['https://www.gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2025/road-traffic-estimates-in-great-britain-2025-headline-figures','https://www.gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2025','https://roadtraffic.dft.gov.uk/about'],source_text='DfT 2025 Great Britain annual motor traffic 342.6 billion vehicle miles; displayed categories cars 262.4, vans 58.8, HGV 16.3, bus 2.0, motorcycle 3.0 sum 342.5. Pedal cycles 3.7 separate. Updated September 30 2026. Units and geography distinguish England 292.6.',template_ids=['dft_gb_motor_component_rounding_geography_dev163'],template_skeleton='national annual vehicle-distance estimate, motor vs pedal category, displayed component sum rounding and geography distinct',lineage_reviewed=True,source_snapshot_sha256=PINS['dft_road_traffic_2025_candidate_20261224.html']),dict(root='eurostat_env_wasmun_municipal_waste_series',aliases=['Eurostat Municipal waste by waste management operations env_wasmun','Eurostat municipal waste per capita news'],source_urls=['https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20260330-1','https://ec.europa.eu/eurostat/databrowser/view/ENV_WASMUN__custom_6659939/default/table?lang=en','https://ec.europa.eu/eurostat/statistics-explained/SEPDF/cache/10360.pdf'],source_text='Eurostat March 30 2026 municipal waste news, 2024 generated 517 kg per capita recycled 248 and reported rate 48.1%. 2023 511 and 246 with 48.0%. Generation 38 kg higher than 2014, 2014 recycled 208 and rate 43.0%. Conditional incompatibility under same scope nearest rounding not proof of cause. Joint Eurostat OECD questionnaire.',template_ids=['eurostat_waste_rate_rounding_conditional_scope_dev163'],template_skeleton='declared per-capita aggregates and recycling percentages, cross-year difference, conditional non-reconciliation of displayed figures under explicit common denominator and rounding assumptions',lineage_reviewed=True,source_snapshot_sha256=PINS['eurostat_municipal_waste_2024_candidate_20261224.html'])]
def fingerprint():return dict(tracked=old_fingerprint(),external={p:sha((R.parent/p).read_bytes()) for p in EXTERNAL})
def worker(request):
    require(set(request)=={'cases','fingerprint','worker_sha256'},'request schema');validate(request['cases']);require(sha(SELF.read_bytes())==request['worker_sha256'],'worker pin')
    before=fingerprint();require(before==request['fingerprint'],'parent worker drift');tic=time.monotonic();rows=[]
    with cached_validators() as stats:
        for x in request['cases']:
            z=current.screen(x['candidate']);require(z['admitted'] is False and z['independence_verified'] is False,'no admission');rows.append(dict(name=x['name'],stage=x['stage'],result=z))
    after=fingerprint();require(before==after,'artifact changed during worker')
    return dict(schema='v36_dev164_current_worker_v1',before=before,after=after,worker_sha256=request['worker_sha256'],results=rows,stats=stats,seconds=round(time.monotonic()-tic,3),independence_verified=False,admitted=False)
def actual():
    dft,eu=candidates();nc,bl=previous_candidates();ga=unknown();ga['source_urls']=['https://www.gao.gov/about/what-gao-does/performance']
    cases=[dict(name=n,stage='current',candidate=c) for n,c in [('dft_candidate',dft),('eurostat_candidate',eu),('ncua_known_control',nc),('blm_known_control',bl),('gao_discovery_control',ga),('unknown_control',unknown())]]
    validate(cases);before=fingerprint();d=dict(cases=cases,fingerprint=before,worker_sha256=sha(SELF.read_bytes()))
    p=subprocess.run([sys.executable,'-B',str(SELF),'--worker'],input=canonical(d),capture_output=True,timeout=240,cwd=R)
    require(p.returncode==0 and p.stderr==b'','isolated worker failed; no result')
    z=strict_json(p.stdout);require(z['before']==before and z['after']==before and fingerprint()==before,'parent/worker drift')
    require(z['worker_sha256']==d['worker_sha256'] and [(x['name'],x['stage']) for x in z['results']]==[(x['name'],x['stage']) for x in cases],'response binding')
    by={r['name']:r['result'] for r in z['results']}
    for name,root in [('ncua_known_control',nc['root']),('blm_known_control',bl['root']),('gao_discovery_control','gao_agency_performance_accountability_series')]:require(root in by[name]['direct_collisions'] and by[name]['excluded'],'known control')
    require(by['unknown_control']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'unknown control')
    require(all(x['computed']==1 for x in z['stats'].values()),'fresh worker verification');require(all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in z['results']),'response policy')
    return dict(schema='v36_dev164_european_actual_screen_v1',candidate_receipt_sha256=PIN,candidates=[dft,eu],worker=z,scope='same-host current Dev161 screen; no match never proves independence; no cached candidate results',scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:sys.stdout.buffer.write(canonical(worker(strict_json(sys.stdin.buffer.read()))))
    elif len(sys.argv)==1:print(canonical(actual()).decode())
    else:raise ValueError('invalid arguments')
