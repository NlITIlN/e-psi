"""A017 prospective public-source intake, not yet admitted or dispatched."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,canonical_url,evaluate
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a017_nfirs_source_candidate.json'
ROOT='usfa_nfirs_2025_participating_departments_snapshot'
URL='https://www.usfa.fema.gov/data-insights/nfirs/'
RAW_SHA='20ec857b66a874586bba022f91acbc1af1844db43aacd2bc7e81ae3326edc271'
TEMPLATE='a017_nfirs_reported_vs_national_scope_v1'
SUMMARY=('Selected factual summary of USFA NFIRS, 2025 Public Data Release dated February 10, 2026. '
         'In 2025, 21,366 fire departments contributed NFIRS records. Participating departments recorded more than 30 million responses across incident types, including nearly 1.1 million fire responses. '
         'USFA describes NFIRS as voluntary and incomplete, covering approximately 63% of annual fire incidents. This is coverage of fire incidents, not of all response types; exact national totals and an exact fire-response share are not supplied in these selected facts. '
         'NERIS launched in 2025 and NFIRS was discontinued in 2026. The USFA summary was last reviewed July 2, 2026.')
def candidate():return dict(root=ROOT,aliases=['USFA NFIRS 2025 PDR','National Fire Incident Reporting System 2025'],source_urls=[URL],source_text=SUMMARY,template_ids=[TEMPLATE,'usfa_nfirs_pdr_series'],template_skeleton='voluntary participating departments and recorded responses versus national estimates, approximate coverage and migration date',lineage_reviewed=True,source_snapshot_sha256=RAW_SHA)
def build():
    c=candidate()
    return dict(schema='v36_a017_nfirs_candidate_v1',candidate=c,source=dict(url=URL,release='2025 PDR, Feb 10 2026',last_reviewed='2026-07-02',last_modified='2026-09-03T21:35:32Z',retrieved_utc='2026-12-23T06:28:15Z',http_status=200,content_type='text/html',bytes=56049,sha256=RAW_SHA,snapshot_location='exact cloud original retained off-Git',selected_anchors_verified=True,scope='published aggregate selected facts, not raw records'),
        rights=dict(policy='https://www.usfa.fema.gov/nfirs/guidelines/index.html',publication_policy='https://apps.usfa.fema.gov/publications/help',status='USFA public aggregate factual summary with attribution; no blanket clearance',third_party_material_not_reused=True,full_html_redistribution_cleared=False,legal_clearance_claimed=False),
        source_provenance=dict(upstream='voluntary participating departments in NFIRS Public Data Release; no raw incident data or NFPA proprietary totals used',known_existing_exact_root_not_found=True,shared_series_to_exclude='NFIRS PDR series and successor migration variants',independence_verified=False),
        prior_seen_check_status='pending_full_composite_before_dispatch',scientific_acceptance=False,model_training=False,human_gold=False,exclude_future_calibration_holdout=True,scientific_admission=False)
def verify():
    x=strict_json(PATH.read_bytes())
    if x!=build():raise ValueError('candidate artifact mismatch')
    return x
def block():
    c=candidate();return dict(root=ROOT,aliases=c['aliases'],urls=[canonical_url(URL)],normalized_content_sha256=sorted({digest(c['source_text']),digest(c['template_skeleton'])}),templates=c['template_ids'],core=False,scientific_admission=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()))
