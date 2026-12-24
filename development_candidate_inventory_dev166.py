"""Append Europe and discovery exposure to immutable Dev155, not scientific admission."""
from pathlib import Path
import json
import development_candidate_inventory_dev155 as old
import development_candidate_inventory_dev118 as v
import european_aggregate_intake_dev163 as a
import source_screen_dev165 as screen
import source_screen_dev161 as discovery
R=Path(__file__).resolve().parent
PINS={'evidence/v36_dev155_development_inventory.json':'8b4366db828d70327853766669455e381a8eb40f63e3495f18a80c53f01c413a','evidence/v36_dev163_european_aggregate_intake.json':'4ffaf043415f69af54420d02b0e60b17e888f56f93bca4f76c92bd290d3abe78','evidence/v36_dev163_source_retrieval.json':a.PIN,'evidence/v36_dev164_european_actual_screen.json':screen.PIN,'evidence/v36_dev161_source_retrieval.json':discovery.PIN}
def load(path):
    b=(R/path).read_bytes();v.req(v.sha(b)==PINS[path],'inventory pin '+path);return json.loads(b)
def report():
    p=list(PINS);prior,source,retrieval,actual,denied=map(load,p)
    v.req(prior==old.report() and source==json.loads(json.dumps(a.audit())) and actual==screen.verify_screen() and denied==discovery.verify(),'replay')
    raw={x['file']:x for x in retrieval if x['captured']}
    specs=[(actual['candidates'][0],'dft_road_traffic_2025_candidate_20261224.html','2025 reference year; updated 2026-09-30','Tables 1–3','billion vehicle miles; motor compared to pedal cycles; GB compared to England; rounded component totals','annual DfT road traffic estimates; accompanying breakdowns are linked, not independent'),
           (actual['candidates'][1],'eurostat_municipal_waste_2024_candidate_20261224.html','2026-03-30 news; 2024, 2023, 2014 reference years','published article aggregate quantities and rates','kg per person and percent; hypothetical rounding versus published values; same scope not assumed','joint Eurostat-OECD questionnaire; related database releases and EPA topic overlap require lineage review')]
    appended=[]
    for c,f,version,locator,units,lineage in specs:
        row=dict(root=c['root'],known_component=None,kind='unassigned_provisional',version=version,locator=locator,source_type_evidence='official aggregate HTML publication',unit_scope_evidence=units,originals=[v.verify_file(R.parent,f,raw[f])],prior_receipt=p[1],prior_receipt_sha256=PINS[p[1]],historical_screen_receipt=p[3],historical_screen_sha256=PINS[p[3]],historical_screen_state='no_match_not_admission',candidate_use='local attributed aggregate own-word factual summary only; no third-party photo, logos, raw source sharing, or blanket material-use clearance',lineage_warning=lineage,candidate_status='pinned_local_factual_draft_candidate_not_approved_for_dispatch',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False)
        row['scope_sha256']=v.sha(v.canonical(row));appended.append(row)
    rows=prior['candidates']+appended;orig=[x for r in rows for x in r['originals']]
    roots={r['root'] for r in rows}
    v.req(len(roots)==len(rows)==12 and len({x['sha256'] for x in orig})==len(orig)==14,'original roster')
    policies=prior['policy_exposure_documents']+[dict(v.verify_file(R.parent,'eurostat_copyright_policy_20261224.html',raw['eurostat_copyright_policy_20261224.html']),kind='policy exposure only, not a source family')]
    discoveries=prior['discovery_only_roots']+[x['root'] for x in discovery.exposures()]
    v.req(len(set(discoveries))==len(discoveries)==8 and not roots&set(discoveries),'discovery roster')
    count=dict(prior['counts']);count.update(seen_records=34,captured_candidate_records=len(rows),verified_original_documents=len(orig),represented_known_components=len({r['known_component'] for r in rows if r['known_component'] is not None}),unassigned_provisional_candidates=sum(r['known_component'] is None for r in rows),verified_policy_documents=len(policies),discovery_only_remaining_roots=len(discoveries))
    result=dict(prior)
    result.update(schema='v36_dev166_development_inventory_v1',parent='8223e89b2b4b0828df97a6b17c563694c74aef49',pins=PINS,counts=count,candidates=rows,appended_candidate_roots=[x['root'] for x in appended],policy_exposure_documents=policies,discovery_only_roots=discoveries,dft_policy_observation_only='OGL v3 and third-party caveat observed in original publication; standalone policy redirect not captured')
    return result
if __name__=='__main__':print(json.dumps(report(),ensure_ascii=True,sort_keys=True,indent=2))
