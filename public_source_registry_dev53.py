"""Source-evidence registry for existing public-document roots only, no scientific admission."""
from pathlib import Path
from collections import Counter
import subprocess
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SNAP='607149e0feaf23e8e40327b06dca1e83ec46ea00'
PATH=BASE/'evidence/v36_public_source_registry_dev53.json'
LOCK='evidence/v36_method_development_lock_dev07_2026-12-23.json'
RIGHTS='evidence/v36_a_provenance_rights_review_2026-12-23.json'
SUPPLEMENT=('evidence/v36_a011_source_snapshot_2026-12-23.json','evidence/v36_a013_bts_source_intake_2026-12-23.json','evidence/v36_a014_bea_source_intake_2026-12-23.json')
# Observed again 09:26--09:27 MSK on respective computers. Cloud checks are recorded
# observations, not recomputed by this Windows-only builder.
CHECKS={
'USGS':dict(sha256='7ec5654133aa5ef64fcfd6d4d23ac64a58f06f51bf1231576ebd8f595ad9257b',bytes=746901,location='MSI project original',checked='2026-12-23 09:26 MSK'),
'BTS':dict(sha256='95ced5d474df4bbfbb77239715ba76b74f8d170f1145003119e385f33336b436',bytes=116768,location='cloud project original',checked='2026-12-23 09:27 MSK'),
'BEA':dict(sha256='8afa822d673b994f710ba67ce0e6455d73d2f7b096df7932556b4dba8b4f1e7b',bytes=51139,location='cloud project original',checked='2026-12-23 09:27 MSK')}
EXTRA_RIGHTS={
'epa_landfill_2018':('https://edg.epa.gov/epa_data_license.html','docs/v36_a006_real_source_ambiguity_candidate.md'),
'nass_corn_2024_vintages':('https://www.nass.usda.gov/data-and-statistics/citation-request','docs/v36_a006_real_source_ambiguity_candidate.md'),
'bls_atus_2025_cps_linked':('https://www.bls.gov/opub/copyright-information.htm','docs/v36_a009_denominator_source_candidate.md'),
'ncses_sed_2024':('https://www.ncses.nsf.gov/about/contact','docs/v36_a009_denominator_source_candidate.md')}
REVIEW_NEEDED={'noncommercial_or_specific_permission_review','upstream_rights_review','explicit_ai_training_restriction'}
def require(x,msg):
    if not x:raise ValueError(msg)
def at(p):return subprocess.check_output(['git','show',SNAP+':'+p],cwd=BASE)
def load(p):return strict_json(at(p))
def build():
    lock=load(LOCK);rights={x['root']:x for x in load(RIGHTS)['roots']}
    rows=[];pins={p:sha(at(p)) for p in (LOCK,RIGHTS,*SUPPLEMENT,*{v[1] for v in EXTRA_RIGHTS.values()})}
    for x in lock['roots']:
        if x['kind']!='public_document':continue
        root=x['root'];rr=rights.get(root);status=x['rights_status']
        require(rr is not None or root in EXTRA_RIGHTS,'policy evidence missing')
        policy,ref=(rr['rights_evidence_url'],RIGHTS) if rr else EXTRA_RIGHTS[root]
        rows.append(dict(root=root,urls=x['document_urls'],known_lineage_component=x['known_lineage_component'],related_roots=x['direct_neighbors'],
                         rights_status_at_prior_review=status,rights_policy_url=policy,rights_evidence=ref,
                         source_bytes='summary_only_no_original_bytes_in_record',original_check=None,
                         future_use_disposition='permission_review_before_additional_use' if status in REVIEW_NEEDED else 'conditional_factual_summary_candidate_only',
                         scientific_admission=False,legal_clearance=False,human_reference=False,independence_verified=False,exclude_future_calibration_holdout=True))
    for label,p in zip(('USGS','BTS','BEA'),SUPPLEMENT):
        x=load(p);r=x['verified_original'] if label=='USGS' else x['source'];rr=x['rights'];check=CHECKS[label]
        require(check['bytes']==r['bytes'] and check['sha256']==r['sha256'],'original snapshot mismatch')
        root=x['root'] if label=='USGS' else x['candidate']['root']
        rows.append(dict(root=root,urls=x['candidate']['source_urls'],known_lineage_component=root,related_roots=[],
                         rights_status_at_prior_review=rr['status'],rights_policy_url=rr['policy'],rights_evidence=p,
                         source_bytes='original_hash_rechecked_outside_repository',original_check=check,
                         future_use_disposition='conditional_factual_summary_candidate_only',
                         scientific_admission=False,legal_clearance=False,human_reference=False,independence_verified=False,exclude_future_calibration_holdout=True))
    require(len(rows)==21 and len({r['root'] for r in rows})==21,'public root roster')
    require(sum(x['future_use_disposition']=='permission_review_before_additional_use' for x in rows)==6,'restricted review roster')
    rows=sorted(rows,key=lambda x:x['root'])
    return dict(schema='v36_public_source_registry_dev53_v1',snapshot=SNAP,scope='existing 21 public document roots, provenance/rights status only, not a population or approved dataset',pins=pins,rows=rows,
        counts=dict(roots=len(rows),original_hash_rechecked=sum(x['original_check'] is not None for x in rows),summary_only=sum(x['original_check'] is None for x in rows),
                    review_before_additional_use=sum(x['future_use_disposition']=='permission_review_before_additional_use' for x in rows),conditional_factual_summary=sum(x['future_use_disposition']=='conditional_factual_summary_candidate_only' for x in rows),
                    known_lineage_components=len({x['known_lineage_component'] for x in rows}),science_admitted=0),
        legal_clearance=False,independence_verified=False,human_reference=False,scientific_acceptance=False,model_training=False)
def verify_local_original():
    p=BASE.parent/'usgs_mcs2025_lithium_candidate.pdf';b=p.read_bytes()
    require(len(b)==CHECKS['USGS']['bytes'] and sha(b)==CHECKS['USGS']['sha256'],'local original mismatch')
    return True
if __name__=='__main__':
    verify_local_original();d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['counts'])
