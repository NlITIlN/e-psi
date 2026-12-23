"""Append-only Dev53 source inventory supplement. No new clearance or admission."""
from pathlib import Path
from b_runner_dev01 import BASE,sha,strict_json,canonical
import a017_nfirs_source_candidate as a17
import a018_nces_source_candidate as a18
import a019_loc_bilingual_source_intake as a19
from source_screen_dev77 import verify_deltas,PINS
PRIOR=BASE/'evidence/v36_public_source_registry_dev53.json'
PRIOR_PIN='250ff7c224cbb60db7990ca430c197804e6d3b69ae854914ed1239b4ada4adaf'
OUT=BASE/'evidence/v36_public_source_registry_dev77.json'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(path,pin):
    b=path.read_bytes();require(sha(b)==pin,'source pin '+path.name);return strict_json(b)
def build():
    parent=read(PRIOR,PRIOR_PIN)
    old=parent['rows'];require(len(old)==21,'parent roster')
    d17=read(a17.PATH,'297a2d0cfc0aa4640947ca121292fd014501961c2eecdfec580f5fb838cf769f')
    d18=read(a18.PATH,'4e3ed98cce0de1a2d5014918880fb555756cf95ed266e28a5b3dc899e00015c3')
    d19,s19=a19.verify_receipts();verify_deltas()
    require(d17==a17.verify() and d18==a18.verify(),'source ledger replay')
    def item(root,urls,source_record,originals,policy,scope,related,transport):
        return dict(root=root,urls=urls,source_ledger=source_record,source_snapshots=originals,rights_policy_urls=policy,rights_scope_at_prior_review=scope,known_related_series=related,transport_status_at_prior_review=transport,
          independent_lineage_verified=False,human_reference=False,legal_clearance=False,scientific_admission=False,exclude_future_calibration_holdout=True,model_training=False,future_use_disposition='conditional_source_factual_summary_candidate_only_no_external_disclosure')
    new=[
      item(a17.ROOT,d17['candidate']['source_urls'],str(a17.PATH.relative_to(BASE)).replace('\\','/'),[dict(url=d17['source']['url'],sha256=d17['source']['sha256'],bytes=d17['source']['bytes'],status='historical_source_verification_record_cloud')],[d17['rights']['policy'],d17['rights']['publication_policy']],d17['rights']['status'],['NFIRS PDR series','NERIS migration variants to review'],'12/12 local transport qualified, not scientific gold'),
      item(a18.ROOT,d18['candidate']['source_urls'],str(a18.PATH.relative_to(BASE)).replace('\\','/'),[dict(url=d18['candidate']['source_urls'][0],sha256=d18['raw_pdf_sha256'],bytes=d18['raw_pdf_bytes'],status='historical_source_verification_record')],d18['rights']['policy'],d18['rights']['scope'],d18['lineage']['upstream_components'],'12/12 local transport qualified, not scientific gold'),
      item(a19.ROOT,[x['url'] for x in d19['sources']],str(a19.SOURCE.relative_to(BASE)).replace('\\','/'),[dict(url=x['url'],sha256=x['sha256'],bytes=x['bytes'],status='verified_local_original_by_intake') for x in d19['sources']],[d19['rights']['policy']],d19['rights']['scope'],['LOC FY2023 English and Spanish editions counted together'],'6/12 local observed, 8B blocked by resource guard; not model failure or scientific gold'),
    ]
    require(len({x['root'] for x in old+new})==24,'root distinctness')
    return dict(schema='v36_public_source_registry_dev77_supplement_v1',parent_sha256=PRIOR_PIN,parent_rows_immutable=True,prior_rows=old,added_rows=new,counts=dict(prior_roots=21,added_roots=3,total_known_roots=24,added_source_snapshots=4,scientific_admission=0),reservation_pins={k:pin for k,(_,pin) in PINS.items()},scope='known public source roots only; prior observations preserved, no claim of independent lineage or comprehensive source coverage. A017 and A018 historic original checks not repeated at generation; A019 local originals checked separately.',legal_clearance=False,independence_verified=False,human_reference=False,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    a19.verify_local_originals();d=build();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),d['counts'])
