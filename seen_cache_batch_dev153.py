"""Dev153 prospective isolated current-chain screen for two captured aggregate candidates."""
from pathlib import Path
import subprocess,sys,time
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import fingerprint as old_fingerprint,cached_validators,unknown
from seen_cache_batch_dev134 import EXTERNAL as OLD,validate,require
import source_screen_dev135 as current
import ftc_hsr_source_dev133 as ft
import fda_activity_source_dev130 as f
from aggregate_source_intake_dev152 import audit,PINS,DERIV
R=Path(__file__).resolve().parent;SELF=Path(__file__).resolve()
EXTERNAL=OLD+tuple(PINS)+tuple(DERIV)+('dev152_source_retrieval_20261224.meta.json',)
RECEIPT=R/'evidence/v36_dev152_aggregate_source_intake.json'
PIN='667dc3b00edc068bb107706e5734ed58a0a042b04827578e75941646d4614ef4'
def candidates():
    require(sha(RECEIPT.read_bytes())==PIN,'source receipt pin');require(strict_json(RECEIPT.read_bytes())==strict_json(canonical(audit())),'source replay')
    return [dict(root='ncua_credit_union_call_report_quarterly_series',aliases=['NCUA Quarterly Credit Union Data Summary 2025 Q4','NCUA Credit Union System Performance Data'],source_urls=['https://ncua.gov/newsroom/press-release/2026/ncua-releases-fourth-quarter-2025-credit-union-system-performance-data','https://ncua.gov/files/publications/analysis/quarterly-data-summary-2025-Q4.pdf','https://ncua.gov/analysis/credit-union-corporate-call-report-data'],source_text='NCUA federally insured credit union quarterly report December 2025. 4287 institutions, 2686 federal and 1601 federally insured state-chartered; 144.7 million members, year before 142.3 and quarter before 144.8. Reported assets 2433.1 billion in Q4 vs 2307.4 previous year. Published release March 2026. Category subset and rounded rates.',template_ids=['ncua_call_report_vintage_subset_rounding_dev152'],template_skeleton='same vintage aggregate financial institution counts, overlapping subset, differing annual and quarterly direction, rounded relative and absolute values',lineage_reviewed=True,source_snapshot_sha256=PINS['ncua_q4_2025_summary_candidate_20261224.pdf']),dict(root='blm_wild_horse_burro_program_statistics_series',aliases=['BLM Wild Horse and Burro Program Data','BLM Public Land Statistics wild horse and burro'],source_urls=['https://www.blm.gov/programs/wild-horse-and-burro/about-the-program/program-data','https://www.blm.gov/about/data/public-land-statistics'],source_text='BLM wild horse and burro program population estimate 85466 March 2026, 73130 March 2025, max AML 25592. FY2025 removed 7853 and placed 8080, not demonstrated same cohort. May 2026 off-range stock 58025 capacity 78751. FY2020 trained cells blank.',template_ids=['blm_program_population_flow_stock_missing_dev152'],template_skeleton='estimated reference-date population, fiscal-year removals and placements, distinct off-range stock and capacity date, explicitly blank historical row',lineage_reviewed=True,source_snapshot_sha256=PINS['blm_wild_horse_burro_candidate_20261224.html'])]
def fingerprint():return dict(tracked=old_fingerprint(),external={p:sha((R.parent/p).read_bytes()) for p in EXTERNAL})
def worker(request):
    require(set(request)=={'cases','fingerprint','worker_sha256'},'request schema');validate(request['cases']);require(sha(SELF.read_bytes())==request['worker_sha256'],'worker pin')
    before=fingerprint();require(before==request['fingerprint'],'parent worker drift');tic=time.monotonic();rows=[]
    with cached_validators() as stats:
        for x in request['cases']:
            z=current.screen(x['candidate']);require(z['admitted'] is False and z['independence_verified'] is False,'no admission');rows.append(dict(name=x['name'],stage=x['stage'],result=z))
    after=fingerprint();require(before==after,'artifact changed during worker')
    return dict(schema='v36_dev153_current_worker_v1',before=before,after=after,worker_sha256=request['worker_sha256'],results=rows,stats=stats,seconds=round(time.monotonic()-tic,3),independence_verified=False,admitted=False)
def actual():
    nc,bl=candidates();cases=[dict(name=n,stage='current',candidate=c) for n,c in [('ncua_candidate',nc),('blm_candidate',bl),('ftc_known_control',ft.candidate()),('fda_known_control',f.candidate()),('unknown_control',unknown())]]
    validate(cases);before=fingerprint();d=dict(cases=cases,fingerprint=before,worker_sha256=sha(SELF.read_bytes()))
    p=subprocess.run([sys.executable,'-B',str(SELF),'--worker'],input=canonical(d),capture_output=True,timeout=240,cwd=R)
    require(p.returncode==0 and p.stderr==b'','isolated worker failed; no result')
    z=strict_json(p.stdout);require(z['before']==before and z['after']==before and fingerprint()==before,'parent/worker drift')
    require(z['worker_sha256']==d['worker_sha256'] and [(x['name'],x['stage']) for x in z['results']]==[(x['name'],x['stage']) for x in cases],'response binding')
    by={r['name']:r['result'] for r in z['results']}
    for name,root in [('ftc_known_control',ft.ROOT),('fda_known_control',f.ROOT)]:require(by[name]==dict(admitted=False,direct_collisions=[root],excluded=True,independence_verified=False,linked_collisions=[]),'known control')
    require(by['unknown_control']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'unknown control')
    require(all(x['computed']==1 for x in z['stats'].values()),'fresh worker verification');require(all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in z['results']),'response policy')
    return dict(schema='v36_dev153_aggregate_actual_screen_v1',candidate_receipt_sha256=PIN,candidates=[nc,bl],worker=z,scope='same-host current Dev135 screen; no match never proves independence; no cached candidate results',scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    if sys.argv[1:]==['--worker']:sys.stdout.buffer.write(canonical(worker(strict_json(sys.stdin.buffer.read()))))
    elif len(sys.argv)==1:print(canonical(actual()).decode())
    else:raise ValueError('invalid arguments')
