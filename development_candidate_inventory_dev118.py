"""Dev118 local development candidate inventory; no approval/admission."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent
PINS={
  "evidence/v36_dev104_source_eligibility_manifest.json": "ca5846ae58dd88ed4b3683fb7a3c4fe2a3a951ae91ad65d060617b0af5af8cff",
  "evidence/v36_a011_source_snapshot_2026-12-23.json": "cbff086f0771c45e4c09897ae1148a473ab0cd23876bf086d66f1a0694ebbbd5",
  "evidence/v36_a019_loc_bilingual_source_draft.json": "013bbdf46522151d58a326a195e3b50cd2a9e8686b1be94da42573adf2d1476b",
  "evidence/v36_eia_2024_linked_source_reference_dev78.json": "0ad651643ed59dbf02acf14b44dd9a102eaeae2a4df01ffcc356ef11433e2f67",
  "evidence/v36_dev97_nara_source_candidate.json": "061b833dab9bb3c5fd3471bb4907a2ca0c54da01f800d960d5ee301d3f4f627b",
  "evidence/v36_dev103_policy_recheck.json": "533d933ded97f29dc1418014120a0e753c57b073227614d0e4b8dc40498ee8a5"
}
CONFIG={
'eia_us_electricity_profile_2024_release_2025_11_10':dict(files=['eia_us_electricity_profile_2024_candidate_20261223.html'],prior='evidence/v36_eia_2024_linked_source_reference_dev78.json',type_basis='official HTML table (captured bytes and prior content type)',unit_basis='prior Dev78 Table 1: MW capacity, MWh annual generation/retail/direct use; displayed rounding differences not measured losses',scope='dated attribution; local own-word official numeric facts only; no raw HTML, images, logos or outside disclosure'),
'loc_fy2023_general_information_bilingual':dict(files=['loc_general_info_candidate_20261223.html','loc_informacion_general_candidate_20261223.html'],prior='evidence/v36_a019_loc_bilingual_source_draft.json',type_basis='two official institutional HTML editions, one family',unit_basis='institutional counts; language editions describe FY2023, not separate source families',scope='local institutional factual summary only; no holdings, photos, logos, full HTML or outside disclosure'),
'nara_fy2024_annual_performance_catalog_digitization':dict(files=['nara_fy2024_performance_candidate_20261223.pdf'],prior='evidence/v36_dev97_nara_source_candidate.json',type_basis='official performance-report PDF',unit_basis='pages, digital objects, citizen contributions and cubic feet are distinct units; do not infer a disjoint population',scope='local own-word NARA-authored institutional numeric facts only; no holdings, third-party material, images, logos, full PDF or outside disclosure'),
'usgs_mcs_lithium_series':dict(files=['usgs_mcs2025_lithium_candidate.pdf'],prior='evidence/v36_a011_source_snapshot_2026-12-23.json',type_basis='official two-page commodity profile PDF (printed pp. 110-111)',unit_basis='prior A011 snapshot: metric tons of lithium content unless indicated otherwise; distinguish percentages, withheld W, estimated values, markers from numeric content',scope='local own-word USGS-authored factual summary only; exclude outside-company price assessments, contact details, third-party materials and full PDF; no outside disclosure'),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def verify_file(root,name,record):
    req(type(name) is str and Path(name).name==name,'exact local basename')
    b=(root/name).read_bytes()
    req(len(b)==record['bytes'] and sha(b)==record['sha256'],'original byte mismatch: '+name)
    return dict(local_basename=name,bytes=len(b),sha256=sha(b),url=record.get('url',record.get('policy')),verified=True)
def report(local_root=R.parent):
    raw={}
    for p,s in PINS.items():
        b=(R/p).read_bytes();req(sha(b)==s,'prior pin changed');raw[p]=json.loads(b)
    m=raw['evidence/v36_dev104_source_eligibility_manifest.json']
    req(len(m['rows'])==26 and m['scientific_admitted_n']==0,'historical roster')
    originals={x['root']:x for x in m['rows'] if x['original_evidence']=='captured_original_verified_in_prior_check'}
    req(set(originals)==set(CONFIG),'unexpected captured roster')
    usgs=raw[CONFIG['usgs_mcs_lithium_series']['prior']]
    req('metric tons of lithium content unless indicated otherwise' in usgs['selected_summary'],'USGS unit evidence')
    nara=raw[CONFIG['nara_fy2024_annual_performance_catalog_digitization']['prior']]
    p=verify_file(local_root,'nara_privacy_use_policy_20261223.html',nara['rights'])
    p['kind']='prior official policy document; exposure evidence, never a source-family alias'
    out=[]
    for key in sorted(CONFIG):
        c=CONFIG[key];r=originals[key];prior=raw[c['prior']]
        req(r['seen'] and r['exclude_future_calibration_holdout'] and not r['legal_clearance'] and not r['scientific_admission'],'scope')
        req(len(c['files'])==len(r['original_records']),'documents roster')
        checked=[verify_file(local_root,f,b) for f,b in zip(c['files'],r['original_records'],strict=True)]
        row=dict(root=key,kind=r['kind'],known_component=r['known_component'],version=r['version'],locator=r['locator'],historical_unknown_fields=r['unknown_fields'],source_type_evidence=c['type_basis'],unit_scope_evidence=c['unit_basis'],originals=checked,prior_receipt=c['prior'],prior_receipt_sha256=PINS[c['prior']],prior_rights_policy_url=r['rights_policy_urls'],prior_rights_record=prior.get('rights'),candidate_use=c['scope'],candidate_status='pinned_local_factual_draft_candidate_not_approved_for_dispatch',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False)
        row['scope_sha256']=sha(canonical(row))
        out.append(row)
    comps={x['known_component'] for x in out if x['known_component'] is not None}
    return dict(schema='v36_dev118_development_candidate_inventory_v1',parent='d8f13a6ce885ee98ee73cf968d3c7e01cc536341',scope='method-development/evaluation partition only; immutable local candidate inventory of already-seen records, not an actual scientific or approved dispatch roster',pins=PINS,counts=dict(seen_records=26,captured_candidate_records=len(out),verified_original_documents=sum(len(x['originals']) for x in out),represented_known_components=len(comps),unassigned_provisional_candidates=sum(x['known_component'] is None for x in out),historical_hash_only=m['counts']['original_evidence']['historical_hash_record_only'],historical_summary_only=m['counts']['original_evidence']['historical_summary_only'],prior_restricted_roots=m['counts']['restricted_roots'],scientific_admitted=0),candidates=out,verified_prior_policy_document=p,scientific_admission=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,candidate_dispatch_authorized=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
