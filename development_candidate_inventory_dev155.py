"""Append-only source inventory, not an independence or dispatch grant."""
from pathlib import Path
import json
import development_candidate_inventory_dev136 as old
import development_candidate_inventory_dev118 as v
import source_screen_dev154 as current
import aggregate_source_intake_dev152 as a
R=Path(__file__).resolve().parent
PINS={'evidence/v36_dev136_development_inventory.json':'03f6dae31c96bfbea1f666b815be30daf9f76e0ccddb4cdebe8860b23b7bc779','evidence/v36_dev152_aggregate_source_intake.json':'667dc3b00edc068bb107706e5734ed58a0a042b04827578e75941646d4614ef4','evidence/v36_dev152_aggregate_retrieval.json':'325274fb3f38865f157cd18fc3ddc372462d9d6f7ccb0f07355048244090e0c2','evidence/v36_dev153_aggregate_actual_screen.json':current.PIN}
def load(p):
    b=(R/p).read_bytes();v.req(v.sha(b)==PINS[p],'inventory pin '+p);return json.loads(b)
def report():
    paths=list(PINS);prior=load(paths[0]);source=load(paths[1]);retrieval=load(paths[2]);screen=load(paths[3])
    v.req(prior==old.report() and source==json.loads(json.dumps(a.audit())) and screen==current.verify_screen(),'source/inventory replay')
    raw={x['file']:x for x in retrieval if x['captured']}
    specs=[(screen['candidates'][0],['ncua_q4_2025_release_candidate_20261224.html','ncua_q4_2025_summary_candidate_20261224.pdf'],'2025 Q4 Call Report; release 2026-03-06','aggregate release and report printed i and 1','membership stocks, prior year vs prior quarter, institution subset/rounding','same Call Report series, alternate release and PDF not separate families'),(screen['candidates'][1],['blm_wild_horse_burro_candidate_20261224.html'],'retrieved 2026-12-24; 2026-03-01 estimate, FY2025 flows, May 2026 holding stock','Population Estimates, Removals, Adoptions, Sales, Transfers, Animals Trained, Off-Range Holding','estimated populations and AML target, fiscal-year flows, holding stock and blank cells','one program series, potential Public Land Statistics upstream/derivative; dates/scope differ')]
    appended=[]
    for c,files,version,locator,units,lineage in specs:
        row=dict(root=c['root'],known_component=None,kind='unassigned_provisional',version=version,locator=locator,source_type_evidence='official agency aggregate HTML/PDF' if len(files)==2 else 'official agency program HTML tables',unit_scope_evidence=units,originals=[v.verify_file(R.parent,f,raw[f]) for f in files],prior_receipt=paths[1],prior_receipt_sha256=PINS[paths[1]],historical_screen_receipt=paths[3],historical_screen_sha256=PINS[paths[3]],historical_screen_state='no_match_not_admission',candidate_use='local attributed aggregate own-word factual summary only; no private record, media, logos, raw source sharing, or blanket material-use clearance',lineage_warning=lineage,candidate_status='pinned_local_factual_draft_candidate_not_approved_for_dispatch',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False)
        row['scope_sha256']=v.sha(v.canonical(row));appended.append(row)
    rows=prior['candidates']+appended;orig=[x for r in rows for x in r['originals']]
    v.req(len({x['root'] for x in rows})==len(rows)==10 and len({x['sha256'] for x in orig})==len(orig)==12,'roster uniqueness')
    policies=prior['policy_exposure_documents']+[dict(v.verify_file(R.parent,f,raw[f]),kind='policy exposure only, not a source family') for f in ('ncua_public_data_policy_20261224.html','blm_digital_rights_policy_20261224.html')]
    derivatives=[dict(local_basename=f,sha256=a.sha(a.read(f)),not_source_document=True,verified=True) for f in a.DERIV]
    discovery=[prior['remaining_discovery_only_root']]+[x['root'] for x in current.exposures()];v.req(len(set(discovery))==len(discovery)==5 and not set(discovery)&{r['root'] for r in rows},'discovery uniqueness')
    count=dict(prior['counts']);count.update(seen_records=32,captured_candidate_records=len(rows),verified_original_documents=len(orig),represented_known_components=len({r['known_component'] for r in rows if r['known_component'] is not None}),unassigned_provisional_candidates=sum(r['known_component'] is None for r in rows),verified_policy_documents=len(policies),discovery_only_remaining_roots=len(discovery),ncua_pdf_text_visual_derivatives=len(derivatives))
    return dict(schema='v36_dev155_development_inventory_v1',parent='221228bf17dcf4b66953039d58db9c728a3d7136',pins=PINS,scope='method-development/evaluation only; purposively seen local candidate records, not a representative or approved dispatch roster',counts=count,candidates=rows,appended_candidate_roots=[x['root'] for x in appended],policy_exposure_documents=policies,ncua_pdf_derivatives=derivatives,treasury_visual_derivative=prior['treasury_visual_derivative'],metadata_dictionary=prior['metadata_dictionary'],rendered_crosschecks_not_originals=prior['rendered_crosschecks_not_originals'],discovery_only_roots=discovery,treasury_policy_observation_only=prior['treasury_policy_observation_only'],historical_dev104_seen_records=26,historical_dev104_counts_unchanged=True,scientific_admission=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,candidate_dispatch_authorized=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
