"""Dev138 local source-reference draft, not validated human gold or model benchmark."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib
import development_candidate_inventory_dev136 as inv
R=Path(__file__).resolve().parent
PINS={
'evidence/v36_dev137_reference_design_prereg.json':'e99a1754497e4677a6a71cb42409f0154be91d90512abbe508df076c0e8188ef',
'evidence/v36_dev136_development_inventory.json':'03f6dae31c96bfbea1f666b815be30daf9f76e0ccddb4cdebe8860b23b7bc779',
'evidence/v36_dev138_reference_challenges_draft.json':'2c46022373e23a7cd7d00bab7a7d5cce08cc72622198a47f3c1d084aceef16c6',
}
KINDS=('faithful','contradiction','unsupported')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def load(p):
    b=(R/p).read_bytes();req(sha(b)==PINS[p],'reference pin '+p)
    return json.loads(b)
def source_receipt(row):
    b=(R/row['prior_receipt']).read_bytes()
    req(sha(b)==row['prior_receipt_sha256'],'source receipt pin')
    return json.loads(b)
def numeric_checks(rows):
    a={r['root']:source_receipt(r) for r in rows}
    keys=list(a)
    e=a[keys[0]]['table_values'];er=a[keys[0]]['reference']
    req(sum(e['capacity_MW'][1:])==1230417 and er['generation_minus_retail_direct_displayed_MWh']==e['generation_MWh'][0]-e['retail_MWh'][0]-e['direct_MWh'][0]==198211944,'EIA')
    loc=a[keys[1]]['summary'];req(all(x in loc for x in ('more than 441,500','nearly 24.5 million','more than 24.5 million','441,500 copyright applications','October 2022')),'LOC scope')
    nar=a[keys[2]]['reference'];req(nar['arithmetic_only_object_sum_2024']==nar['pages_2024']==197+129==326 and nar['fy2024_percentage_target_gap_pp']==90-85==5 and not nar['percentage_denominator_identified'],'NARA')
    u=a[keys[3]]['selected_summary'];req(all(x in u for x in ('mine production W','apparent consumption W','excludes U.S. production','240,000','estimated 2024')),'USGS')
    tr=a[keys[4]]['reference'];req(tr['displayed_monthly_sum'][0]==368940+357099==726039 and tr['displayed_rows']['FY2026_April'][2]==622319-837343==-215024,'Treasury')
    nl=a[keys[5]]['reference']['rows']['All'];req(round(F(nl['personal_author_occurrences'],nl['records_with_personal_author_information']),2)==F('4.39') and round(F(nl['personal_author_occurrences'],nl['total_records']),2)==F('4.30'),'NLM')
    fa=a[keys[6]]['reference'];req(fa['annual_approvals']==689 and fa['erroneous_parent_plus_children']==689+92+137+85==1003 and fa['monthly_pending_sum']==16223 and not fa['annual_unique_pending_identified'],'FDA')
    ft=a[keys[7]]['reference'];req(ft['sum_discrepancies'][1]['reported_total']==111 and ft['sum_discrepancies'][1]['component_sum']==45+68==113 and sum(map(F,ft['FY2025']['dictionary_shares']))==1 and ft['FY2025']['displayed_fractions']==['0.01','0.01'],'FTC')
    return ['EIA_exact_arithmetic','LOC_edition_terms','NARA_unit_arithmetic','USGS_withheld_and_exclusion','Treasury_signed_and_rounded','NLM_exact_denominators','FDA_parent_and_stock','FTC_reported_vs_computed_and_share']
def report(local_root=R.parent):
    paths=list(PINS);p=load(paths[0]);i=load(paths[1]);draft=load(paths[2])
    req(i==inv.report(local_root),'inventory replay mismatch')
    req(p['inventory_sha256']==PINS[paths[1]],'prereg inventory pin')
    req(type(draft) is list and len(draft)==16 and len({x['id'] for x in draft})==16,'draft roster')
    req([x['root'] for x in p['candidate_records']]==[x['root'] for x in i['candidates']],'root order')
    exp=[(c['root'],k,construct) for c in p['candidate_records'] for k,construct in zip(c['challenge_ids'],c['constructs'],strict=True)]
    req([x[1] for x in exp]==[x['id'] for x in draft],'challenge order')
    req(p['reference_variants']==list(KINDS) and p['planned_reference_variants']==48,'prereg variant count')
    checks=numeric_checks(i['candidates'])
    by={x['root']:x for x in i['candidates']}
    challenges=[];key=[];prompt=[]
    for (root,cid,construct),d in zip(exp,draft,strict=True):
        req(set(d)=={'id','dossier','faithful','contradiction','unsupported','rationales'} and type(d['rationales']) is list and len(d['rationales'])==3,'draft schema')
        req(all(type(d[k]) is str and d[k].strip() for k in ('dossier',*KINDS)) and all(type(x) is str and x.strip() for x in d['rationales']),'draft text')
        req(len({d[k] for k in KINDS})==3,'variant duplicate')
        row=by[root]
        scope=dict(root=root,scope_sha256=row['scope_sha256'],source_receipt=row['prior_receipt'],source_receipt_sha256=row['prior_receipt_sha256'],source_document_sha256=[x['sha256'] for x in row['originals']],challenge_id=cid,construct=construct,dossier_sha256=sha(d['dossier'].encode()))
        scope['reference_scope_sha256']=sha(canonical(scope))
        challenges.append(scope)
        # Unique opaque row ids prevent an obvious faithful/contradiction/unsupported ID leak.
        for k,rationale in zip(KINDS,d['rationales'],strict=True):
            rid=sha(canonical([cid,d[k]]))[:20]
            prompt.append(dict(row_id=rid,challenge_id=cid,dossier=d['dossier'],statement=d[k]))
            key.append(dict(row_id=rid,challenge_id=cid,expected_author_label=k,rationale=rationale,reference_scope_sha256=scope['reference_scope_sha256']))
    req(len({x['row_id'] for x in prompt})==len(prompt)==len(key)==48,'opaque ID uniqueness')
    prompt.sort(key=lambda x:x['row_id']);key.sort(key=lambda x:x['row_id'])
    return dict(schema='v36_dev138_source_reference_draft_v1',parent='13d65c4b2c40b66975127f7c7d8f7499183eac14',pins=PINS,
        scope='method-development/evaluation only; author-authored draft based on already-seen records, not independent gold, not dispatch-approved',
        challenge_scopes=challenges,local_prompt_only=prompt,local_author_key=key,
        logical_prompt_sha256=sha(canonical(prompt)),logical_key_sha256=sha(canonical(key)),numeric_scope_checks=checks,
        candidate_count=8,challenge_count=16,reference_variant_count=48,per_challenge_variant_counts={k:16 for k in KINDS},
        human_reference=False,independent_semantic_review=False,independence_verified=False,legal_clearance=False,
        candidate_dispatch_authorized=False,scientific_admission=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
