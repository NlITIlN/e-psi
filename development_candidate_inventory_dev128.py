"""Dev128 append-only source inventory, not an independence or dispatch grant."""
from pathlib import Path
import json
import development_candidate_inventory_dev118 as v
import treasury_mts_source_dev120 as t
import nlm_authors_source_dev126 as n
import source_screen_dev122 as st
import source_screen_dev127 as sn
R=Path(__file__).resolve().parent
PINS={
    'evidence/v36_dev118_development_candidate_inventory.json':'5914ab87eed885824d5997816ab94829b1a46450fab90ff2677ec84e988c357d',
    'evidence/v36_dev120_treasury_source_candidate.json':'f7e5f4437ed2e13186b288e3f32f71986376f4d63c70127077a7dd9a862e2d3c',
    'evidence/v36_dev126_nlm_source_candidate.json':'51b2a2f16450fab0029d8cb5649b1cb69000d2f299ef0c6c1c493046d78c33fa',
    'evidence/v36_dev121_treasury_actual_screen.json':st.PIN,
    'evidence/v36_dev127_nlm_actual_screen.json':sn.PIN,
}
def load(path):
    b=(R/path).read_bytes()
    v.req(v.sha(b)==PINS[path],'inventory receipt pin '+path)
    return json.loads(b)
def new_row(candidate,original,receipt,screen,unit,kind,rights,lineage):
    c=candidate['candidate'];s=candidate['diagnostic_scope']
    row=dict(root=c['root'],known_component=None,kind='unassigned_provisional',
             version=s['version'],locator=s['locator'],source_type_evidence=kind,
             unit_scope_evidence=unit,originals=[original],prior_receipt=receipt,
             prior_receipt_sha256=PINS[receipt],historical_screen_receipt=screen,
             historical_screen_sha256=PINS[screen],historical_screen_state='no_match_not_admission',
             candidate_use=rights,lineage_warning=lineage,
             candidate_status='pinned_local_factual_draft_candidate_not_approved_for_dispatch',
             seen=True,exclude_future_calibration_holdout=True,independence_verified=False,
             legal_clearance=False,human_reference=False,scientific_admission=False)
    row['scope_sha256']=v.sha(v.canonical(row))
    return row
def report(local_root=R.parent):
    paths=list(PINS); prior=load(paths[0]); treasury=load(paths[1]); nlm=load(paths[2])
    v.req(prior==v.report(local_root),'Dev118 replay mismatch')
    v.req(treasury==t.build(local_root) and nlm==n.build(local_root),'candidate replay mismatch')
    v.req(load(paths[3])==st.verify_screen() and load(paths[4])==sn.verify_screen(),'historical screen replay mismatch')
    ts=treasury['source']; ns=nlm['source_evidence']['source']
    tr=new_row(treasury,v.verify_file(local_root,t.PDF,ts),paths[1],paths[3],
               'displayed USD millions, signed deficit, monthly vs overlapping fiscal YTD; unrounded value unavailable',
               'official MTS PDF, Table 1 visual cross-check',
               treasury['rights_observation'],treasury['related_series'])
    nr=new_row(nlm,v.verify_file(local_root,n.SOURCE,dict(ns,url=ns['final_url'])),paths[2],paths[4],
               'all records vs those with author info, occurrences, conditional mean; publication bins vs snapshot date',
               nlm['source_type'],nlm['rights_observation'],nlm['related_series'])
    rows=prior['candidates']+[tr,nr]
    v.req(len({x['root'] for x in rows})==len(rows)==6,'duplicate candidate')
    orig=[x for r in rows for x in r['originals']]
    v.req(len({x['sha256'] for x in orig})==len(orig)==7,'duplicate original document')
    p=[]
    for label,name in (('redirect',n.REDIRECT),('policy',n.POLICY_FILE)):
        m=nlm['source_evidence'][label]
        p.append(dict(v.verify_file(local_root,name,dict(m,url=m['final_url'])),kind='policy exposure only, not a source family'))
    policies=[prior['verified_prior_policy_document']]+p
    count=dict(prior['counts'])
    count.update(seen_records=28,captured_candidate_records=len(rows),
        verified_original_documents=len(orig),represented_known_components=len({x['known_component'] for x in rows if x['known_component'] is not None}),
        unassigned_provisional_candidates=sum(x['known_component'] is None for x in rows),
        verified_policy_documents=len(policies),treasury_visual_derivatives=1)
    return dict(schema='v36_dev128_development_candidate_inventory_delta_v1',parent='e2ee6a7a39c01b5cbc63ff3e8e0331c6b1401ed3',
        scope='method-development/evaluation partition only; already seen, local factual candidate drafts, not an independent sample, approved roster or training data',
        pins=PINS,counts=count,historical_dev104_seen_records=26,historical_dev104_counts_unchanged=True,
        historical_dev118_candidate_records=4,appended_candidate_roots=[tr['root'],nr['root']],
        candidates=rows,policy_exposure_documents=policies,
        treasury_policy_observation_only=treasury['rights_observation'],
        treasury_visual_derivative=dict(local_basename=t.PNG,sha256=t.PNG_SHA,verified=True,not_source_document=True),
        current_exclusion_chain='Dev127 append-only reservation over Dev122; exact hashes and semantic summary/template aliases reserved; not general independence proof',
        scientific_admission=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,
        candidate_dispatch_authorized=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
