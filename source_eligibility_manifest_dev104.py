"""Dev104 append-only provenance inventory, not an admission gate."""
from collections import Counter
import hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
PINS={
'v36_dev96_source_denominator':'0100e33e4b02e6a8c2c462611e15a8ca1e69cd353db3765608042454dd742343',
'v36_dev97_nara_source_candidate':'061b833dab9bb3c5fd3471bb4907a2ca0c54da01f800d960d5ee301d3f4f627b',
'v36_dev97_nara_actual_screen':'9ff2411e07ab43a2c03f2f4a64b64c845cb40c7a12305d0b45ebc924d4aa2665',
'v36_dev101_source_corroboration':'9498793e27c16958d1dd3879f8965257f3387e46ae4f8a5d4b51806ae216af8a',
'v36_dev103_policy_recheck':'533d933ded97f29dc1418014120a0e753c57b073227614d0e4b8dc40498ee8a5',
'v36_public_source_registry_dev77':'1001cf8efd11c2ae11cf3e869d17df9c97367fd39c98c4ed70f4a5ec19f975b6',
'v36_a_provenance_rights_review_2026-12-23':'4c7689e4476f95ece5896c22c949a0eafe2bb7b5b38290f899cd82720e3c59d0',
'v36_eia_2024_linked_source_reference_dev78':'0ad651643ed59dbf02acf14b44dd9a102eaeae2a4df01ffcc356ef11433e2f67',
'v36_a017_nfirs_source_candidate':'297a2d0cfc0aa4640947ca121292fd014501961c2eecdfec580f5fb838cf769f',
'v36_a018_nces_source_candidate':'4e3ed98cce0de1a2d5014918880fb555756cf95ed266e28a5b3dc899e00015c3',
'v36_a019_loc_bilingual_source_draft':'013bbdf46522151d58a326a195e3b50cd2a9e8686b1be94da42573adf2d1476b',
'v36_a011_source_snapshot_2026-12-23':'cbff086f0771c45e4c09897ae1148a473ab0cd23876bf086d66f1a0694ebbbd5',
'v36_a013_bts_source_intake_2026-12-23':'f87014efc2a72715d337028a47de339cde46217ec54e18260090d87dab2a3d50',
'v36_a014_bea_source_intake_2026-12-23':'57c979c09db0387e06ecdd25f47f5b3dbe019378c6904d01c39f903a9a2c1556'}
DOC_PINS={'docs/v36_a006_real_source_ambiguity_candidate.md':'263d06a9f58ff01cca369dae4f32b82eac8dbfc2004ac79bb5947e31e410dedf','docs/v36_a009_denominator_source_candidate.md':'3d6bc00e7fbc1a9c6970ef8cac3ebf7b81ad54039ca8dabcaee1857cf638604c'}
def filename(k): return 'evidence/'+k+'.json'
def load(base=BASE):
    data={}
    for k,h in PINS.items():
        b=(base/filename(k)).read_bytes()
        if hashlib.sha256(b).hexdigest()!=h:raise ValueError('pinned source changed: '+k)
        data[k]=json.loads(b)
    for path,h in DOC_PINS.items():
        if hashlib.sha256((base/path).read_bytes()).hexdigest()!=h:raise ValueError('pinned source changed: '+path)
    return data
def build(base=BASE):
    d=load(base)
    previous=d['v36_dev96_source_denominator']
    reg=d['v36_public_source_registry_dev77']
    rights={x['root']:x for x in d['v36_a_provenance_rights_review_2026-12-23']['roots']}
    sources={x['root']:x for x in reg['prior_rows']+reg['added_rows']}
    restricted={x['root']:x for x in d['v36_dev103_policy_recheck']['rows']}
    corr=d['v36_dev101_source_corroboration']
    nara=d['v36_dev97_nara_source_candidate']; screen=d['v36_dev97_nara_actual_screen']
    eia=d['v36_eia_2024_linked_source_reference_dev78']
    if screen['source_candidate_sha256']!=PINS['v36_dev97_nara_source_candidate'] or screen['candidate']!=nara['candidate']:raise ValueError('NARA screen mismatch')
    metadata={
    'bea_nipa_gdp_2024q4_estimate_vintages':('BEA 25-10, 2025-03-27; superseded archive','4th quarter and year 2024 third estimate','BEA NIPA estimate vintages',None,'v36_a014_bea_source_intake_2026-12-23'),
    'bts_us_airline_traffic_monthly_series':('BTS 14-25, 2025-03-14','December 2024 US airline traffic release','BTS monthly airline traffic series',None,'v36_a013_bts_source_intake_2026-12-23'),
    'usgs_mcs_lithium_series':('MCS 2025','Lithium profile, p. 111 footnote markers','USGS MCS annual Lithium commodity profile',None,'v36_a011_source_snapshot_2026-12-23'),
    'usfa_nfirs_2025_participating_departments_snapshot':('2025 PDR, February 10 2026','Published aggregate selected facts','NFIRS PDR series / NERIS migration variants','Voluntary participating departments; recorded responses versus approximate national fire incident coverage','v36_a017_nfirs_source_candidate'),
    'nces_coe2024_acgr_edfacts_pss_measure_contrast':('Condition of Education 2024','High School Graduation Rates, pp. 1-2, 7-8','EDFacts ACGR public series / PSS private school survey','Different cohorts and denominators; public four-year ACGR vs private enrolled 12th graders','v36_a018_nces_source_candidate'),
    'loc_fy2023_general_information_bilingual':('FY2023 described in current HTML, not 2023 capture','Year 2023 at a Glance / Spanish equivalent','LOC English and Spanish editions','Institutional counts, two editions of one family','v36_a019_loc_bilingual_source_draft'),
    'eia_us_electricity_profile_2024_release_2025_11_10':('2024 profile, released 2025-11-10','Table 1','EIA-860 / EIA-861 / EIA-923; linked earlier EIA FAQ','MW capacity, MWh generation/retail/direct use','v36_eia_2024_linked_source_reference_dev78'),
    'census_2020_apportionment':('CB21-CN.30, 2021-04-26','Resident count and 2010 comparison','US Census 2020 apportionment','Persons resident in 50 states and DC, April 1 2020','v36_dev101_source_corroboration'),
    'bls_april_2020_employment_snapshot':('USDL-20-0815, 2020-05-08; corrections May 11 / Sep 23','Household and establishment paragraphs; archived correction','BLS CPS / CES: distinct streams, further linkage not established','Unemployment percent / percentage points; payroll jobs change, not population','v36_dev101_source_corroboration')}
    doc_metadata={
      'epa_landfill_2018':('Observed 2026-12-22, reference 2018','Landfilling / Trends - 1960 to Today','EPA National Overview of Materials, Wastes and Recycling','US short tons of municipal solid waste, distinct reported values','publisher factual summary'),
      'nass_corn_2024_vintages':('2025-01-10 and 2026-01-12 editions','Crop Production 2024/2025 Summary, national corn production tables','USDA NASS crop production annual series','Thousand bushels of US corn for grain, 2024 vintage estimates','published statistical tables'),
      'bls_atus_2025_cps_linked':('2025 ATUS released 2026-06-25','Definitions; Tables 1 and 2; technical note','BLS ATUS sample from final CPS interview','Daily hours all civilian population 15+ vs participants, participation percent','published statistical survey summary'),
      'ncses_sed_2024':('2024 SED, academic year 2023-07-01 to 2024-06-30','Data source section','NCSES Survey of Earned Doctorates','Eligible research doctorates, institutions, survey response rate; include administrative records for nonrespondents','published statistical survey summary')}
    rows=[]
    for old in previous['rows']:
        root=old['root']; prior=sources.get(root,{}); rule=rights.get(root,{})
        version,locator,upstream,unit_scope,extra=metadata.get(root,(None,rule.get('locator'),rule.get('upstream'),None,None))
        paths={filename('v36_dev96_source_denominator')}
        if prior:paths.add(prior.get('rights_evidence') or prior['source_ledger'])
        if extra:paths.add(filename(extra))
        policies=prior.get('rights_policy_urls') or [prior.get('rights_policy_url') or eia['rights']['policy']]
        records=[x for x in previous['current_originals'] if x['root']==root]
        if old['original_evidence']=='current_local_bytes_verified':tier='captured_original_verified_in_prior_check'
        elif old['original_evidence']=='historical_hash':
            tier='historical_hash_record_only'; records=prior.get('source_snapshots') or [prior['original_check']]
        else:tier='historical_summary_only'
        current=None
        if root==corr['census']['root']:current={'status':corr['census']['status'],'snapshots':corr['census']['snapshots'],'historical_original_hash_available':False}
        if root==corr['bls']['root']:current={'status':corr['bls']['status'],'direct_http_status':corr['bls']['direct_http_status'],'correction_dates':corr['bls']['correction_dates'],'historical_original_hash_available':False,'original_sha256':None}
        policy_review=restricted.get(root)
        if policy_review:
            paths.add(filename('v36_dev103_policy_recheck')); status='restricted_pending_specific_rights_determination'
        elif old['kind']=='linked_variant':status='linked_variant_excluded'
        else:status='known_seen_not_admitted'
        source_type=rule.get('source_type')
        if root in doc_metadata:version,locator,upstream,unit_scope,source_type=doc_metadata[root]
        info=dict(version=version,locator=locator,upstream=upstream,source_type=source_type,unit_scope=unit_scope)
        rows.append(dict(root=root,kind=old['kind'],urls=old['urls'],known_component=old['known_component'],known_related_series=old['recorded_related_series'],**info,
            unknown_fields=[k for k,v in info.items() if v is None],original_evidence=tier,original_records=records,current_corroboration=current,
            prior_rights_disposition=old['rights_disposition'],rights_policy_urls=policies,policy_review=policy_review,eligibility_status=status,evidence_paths=sorted(paths),
            seen=True,exclude_future_calibration_holdout=True,scientific_admission=False,legal_clearance=False,human_reference=False,independence_verified=False,independent_unit_id=None))
    c=nara['candidate']
    rows.append(dict(root=c['root'],kind='provisional_screened_candidate',urls=c['source_urls'],known_component=None,provisional_component_candidate=c['root'],known_related_series=nara['lineage']['related_series'],
        version='FY2024 Annual Performance Report',locator='APP-4 and APP-5, objectives 1.1 and 1.2',upstream='NARA annual performance / Catalog digitization',source_type='published agency performance report',
        unit_scope='Pages, digital objects, citizen contributions and cubic feet are distinct measures; no established disjoint partition.',unknown_fields=[],
        original_evidence='captured_original_verified_in_prior_check',original_records=[nara['source']],current_corroboration=None,
        prior_rights_disposition='conditional_factual_summary_candidate_only_no_external_disclosure',rights_policy_urls=[nara['rights']['policy']],policy_review=None,
        eligibility_status='provisional_screened_not_admitted',evidence_paths=[filename('v36_dev97_nara_source_candidate'),filename('v36_dev97_nara_actual_screen')],
        screen_status={'known_artifact_collision':screen['known_artifact_collision'],'known_coverage_only':screen['known_coverage_only'],'admitted':False},
        seen=True,exclude_future_calibration_holdout=True,scientific_admission=False,legal_clearance=False,human_reference=False,independence_verified=False,independent_unit_id=None))
    rows.sort(key=lambda x:x['root'])
    return dict(schema='v36_dev104_source_eligibility_manifest_v1',scope='method-development/evaluation partition only; metadata ledger, not proof of legal or scientific eligibility',pins={**{filename(k):v for k,v in PINS.items()},**DOC_PINS},rows=rows,known_edges=previous['known_edges'],known_graph_not_exhaustive=True,
        missing_field_reason='not explicitly resolved in pinned metadata; do not infer from root name',
        counts=dict(rows=len(rows),known_registered_roots=sum(r['kind']=='known_root' for r in rows),linked_variants=sum(r['kind']=='linked_variant' for r in rows),provisional_candidates=1,known_components=len({r['known_component'] for r in rows if r['known_component'] is not None}),restricted_roots=len(restricted),original_evidence=dict(Counter(r['original_evidence'] for r in rows)),scientifically_admitted=0),
        new_model_calls=0,model_training=False,holdout_access=False,calibration_access=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admitted_n=0,nominal_n=None,nominal_cp_bound=None)
if __name__=='__main__':print(json.dumps(build(),ensure_ascii=True,sort_keys=True,indent=2))
