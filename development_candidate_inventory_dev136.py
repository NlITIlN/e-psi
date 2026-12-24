"""Dev136 bounded source intake inventory after FDA and FTC, not an independence grant."""
from pathlib import Path
import json
import development_candidate_inventory_dev128 as old
import development_candidate_inventory_dev118 as v
import fda_activity_source_dev130 as f
import ftc_hsr_source_dev133 as ft
import source_screen_dev132 as sf
import source_screen_dev135 as st
R=Path(__file__).resolve().parent
PINS={
'evidence/v36_dev128_development_inventory_delta.json':'4209c91fee6bda09a59ec9216a14aef9eefeed6715efa5cc095b0824a6eabc88',
'evidence/v36_dev130_fda_source_candidate.json':'718dad3d98245c165982ff6f34f8ec9128795bdf13956705f8b370008b93a434',
'evidence/v36_dev133_ftc_source_candidate.json':'ada66c3c33838b59ce24df30e768515e418651fcb19c5254d4b94c1046d7b38f',
'evidence/v36_dev131_fda_actual_screen.json':sf.PIN,
'evidence/v36_dev134_ftc_actual_screen.json':st.PIN,
}
def load(path):
    b=(R/path).read_bytes();v.req(v.sha(b)==PINS[path],'inventory receipt pin '+path)
    return json.loads(b)
def new_row(candidate,original,receipt,screen,unit,kind,history):
    c=candidate['candidate'];s=candidate['diagnostic_scope']
    row=dict(root=c['root'],known_component=None,kind='unassigned_provisional',
             version=s['version'],locator=s['locator'],source_type_evidence=kind,
             unit_scope_evidence=unit,originals=[original],prior_receipt=receipt,
             prior_receipt_sha256=PINS[receipt],historical_screen_receipt=screen,
             historical_screen_sha256=PINS[screen],historical_screen_state=history,
             candidate_use=candidate['rights_observation'],lineage_warning=candidate['related_series'],
             candidate_status='pinned_local_factual_draft_candidate_not_approved_for_dispatch',
             seen=True,exclude_future_calibration_holdout=True,independence_verified=False,
             legal_clearance=False,human_reference=False,scientific_admission=False)
    row['scope_sha256']=v.sha(v.canonical(row))
    return row
def report(local_root=R.parent):
    paths=list(PINS); prior=load(paths[0]);fda=load(paths[1]);ftc=load(paths[2])
    v.req(prior==old.report(local_root),'Dev128 replay mismatch')
    v.req(fda==f.build(local_root) and ftc==ft.build(local_root),'source candidate replay mismatch')
    v.req(load(paths[3])==sf.verify_screen() and load(paths[4])==st.verify_screen(),'source screen replay mismatch')
    fm=fda['source_evidence']['source'];tm=ftc['source_evidence'][ft.SOURCE]
    fr=new_row(fda,v.verify_file(local_root,f.SOURCE,dict(fm,url=fm['final_url'])),paths[1],paths[3],
               'nested flow metrics, parent paths, monthly stocks, quarterly time statistics','official FDA HTML tables','no_match_not_admission')
    tr=new_row(ftc,v.verify_file(local_root,ft.SOURCE,dict(tm,url=tm['final_url'])),paths[2],paths[4],
               'annual administrative count units, agency shares vs adjusted rates, source discrepancies and report vintages','official FTC CSV plus dictionary','already_seen_discovery_root_exact_collision_not_new_family')
    rows=prior['candidates']+[fr,tr]
    v.req(len({x['root'] for x in rows})==len(rows)==8,'duplicate candidate')
    orig=[x for r in rows for x in r['originals']]
    v.req(len({x['sha256'] for x in orig})==len(orig)==9,'duplicate original document')
    pm=fda['source_evidence']['policy'];tp=ftc['source_evidence'][ft.POLICY_FILE];dm=ftc['source_evidence'][ft.DICT]
    policies=prior['policy_exposure_documents']+[dict(v.verify_file(local_root,f.POLICY_FILE,dict(pm,url=pm['final_url'])),kind='policy exposure only, not a source family'),dict(v.verify_file(local_root,ft.POLICY_FILE,dict(tp,url=tp['final_url'])),kind='policy exposure only, not a source family')]
    dictionary=dict(v.verify_file(local_root,ft.DICT,dict(dm,url=dm['final_url'])),kind='verified metadata dictionary, same FTC root and not source observations')
    count=dict(prior['counts'])
    count.update(seen_records=30,captured_candidate_records=len(rows),verified_original_documents=len(orig),
        represented_known_components=len({x['known_component'] for x in rows if x['known_component'] is not None}),
        unassigned_provisional_candidates=sum(x['known_component'] is None for x in rows),verified_policy_documents=len(policies),
        verified_metadata_dictionaries=1,discovery_only_remaining_roots=1)
    return dict(schema='v36_dev136_bounded_development_inventory_v1',parent='01d82f57510ff2cae8f60249d3183b78605b0e7d',
        scope='method-development/evaluation partition only; already seen, local factual candidate drafts, not an independent sample, approved roster or training data',
        pins=PINS,counts=count,historical_dev104_seen_records=26,historical_dev104_counts_unchanged=True,
        historical_dev128_candidate_records=6,appended_candidate_roots=[fr['root'],tr['root']],
        candidates=rows,policy_exposure_documents=policies,metadata_dictionary=dictionary,
        treasury_visual_derivative=prior['treasury_visual_derivative'],treasury_policy_observation_only=prior['treasury_policy_observation_only'],
        rendered_crosschecks_not_originals=ftc['rendered_public_crosschecks'],remaining_discovery_only_root='usps_fy2025_2026_reporting_vintages',
        discovery_exposure_history='Dev132 FTC and USPS discovery-only; FTC upgraded once in Dev135. USPS not downloaded; not included in 30 records.',
        current_exclusion_chain='Dev135 over Dev132; same-source dictionary and report vintages reserved; not general independence proof',
        scientific_admission=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,
        candidate_dispatch_authorized=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
