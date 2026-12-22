"""Hash-pinned candidate intake inventory, explicitly not a research corpus freeze."""
from pathlib import Path
import hashlib,json
from collections import Counter
from b_transfer_reference import ROOTS,FAMILIES,render,B_ARMS
from eval_exclusion_reference import make as make_denylist, PATH as DENYLIST
BASE=Path(__file__).parent

A_LEGACY=[('a001','nasa_moon_facts','https://science.nasa.gov/moon/facts/',4),('a002','noaa_ocean_depth','https://oceanexplorer.noaa.gov/ocean-fact/ocean-depth/',8),('a003','usgs_earth_water','https://www.usgs.gov/water-science-school/science/how-much-water-there-earth',4),('a003','nist_si_base_units','https://www.nist.gov/si-redefinition/definitions-si-base-units',4),('a003','nps_statue_liberty','https://www.nps.gov/stli/learn/statue-of-liberty-facts.htm',4)]

def sha(raw):return hashlib.sha256(raw).hexdigest()
def artifact(rel):
    p=BASE/rel
    if not p.is_file():raise ValueError('missing artifact '+rel)
    return {'path':rel,'sha256':sha(p.read_bytes())}
def load(rel):return json.loads((BASE/rel).read_bytes())

def a_roots():
    roots=[]
    for batch,root,url,n in A_LEGACY:
        roots.append(dict(root=root,source=url,authored_count=n,batch=batch,tier='machine_provisional',admitted=False,provenance_verified_independent=False,artifacts=[artifact('docs/v36_train_annotation_packet_'+batch+'.md'),artifact('evidence/v36_'+batch+'_machine_annotation_2026-12-22.md')],blockers=['no_human_gold','lineage_and_rights_review','legacy_packet_slot_contract_partial']))
    for batch in ('a004','a005'):
        path='fixtures/task_a_source_backed_'+batch+'.json';d=load(path); counts=Counter(x['family'] for x in d['cases']);
        for f in d['families']:
            roots.append(dict(root=f['root'],source=f['source'],authored_count=counts[f['letter']],batch=batch,tier='machine_provisional',admitted=False,provenance_verified_independent=False,artifacts=[artifact(path),artifact('evidence/v36_'+batch+'_machine_annotation_2026-12-22.json')],blockers=['no_human_gold','lineage_and_rights_review','preserved_slot_or_quotation_disagreement_requires_review']))
    for root in roots:
        root['reserved_train_only_candidate']=True; root['exclude_future_calibration_holdout']=True
        if root['batch']=='a003': root['artifacts'].append(artifact('evidence/v36_a003_preregistered_key_erratum.md'))
    if len(roots)!=14 or sum(x['authored_count'] for x in roots)!=65 or len({x['root'] for x in roots})!=14 or len({x['source'] for x in roots})!=14:raise ValueError('A inventory changed')
    return roots

def packet():
    a=a_roots()
    b=[dict(root='fictional_blue_disk',group='b_authored_shared_protocol',tier='technical_fixture',admitted=False,source='authored_synthetic',artifacts=[artifact('bc_candidate_reference.py'),artifact('evidence/v36_b_grammar_2026-12-22.json'),artifact('evidence/v36_b_prior_2026-12-22.json'),artifact('evidence/v36_b_asymmetric_2026-12-22.json')],note='Same-family grammar-condition 72 calls; variants and identical repeats are not independent.')]
    for root in ROOTS:
        b.append(dict(root=root,group='b_authored_shared_protocol',tier='technical_fixture',admitted=False,source='authored_synthetic',prompt_sha256=[sha(render(root,k).encode()) for k in B_ARMS],artifacts=[artifact('b_transfer_reference.py'),artifact('docs/v36_b_transfer_preregistration.md'),artifact('evidence/v36_b_transfer_2026-12-22.json'),artifact('evidence/v36_b_transfer_control_sensitivity_2026-12-22.json')],note='Distinct finite representation/profile, shared author and protocol; nine arms per model, no claim of empirical independence.'))
    c=[dict(root='fictional_notebook',group='c_live_shared_protocol',tier='technical_fixture',admitted=False),dict(root='fictional_desk_tray',group='c_live_shared_protocol',tier='technical_fixture',admitted=False)]
    for x in c:x['artifacts']=[artifact('evidence/v36_c_live_2026-12-22.json'),artifact('evidence/v36_c_live_annotations_2026-12-22.json'),artifact('evidence/v36_c_live_descriptive_2026-12-22.json')]
    for root in ('lamp','box','clock'):
        c.append(dict(root='c_rubric_'+root,group='c_rubric_shared_author',tier='technical_fixture',admitted=False,artifacts=[artifact('evidence/v36_c_rubric_prospective_2026-12-22.json'),artifact('evidence/v36_c_rubric_comparison_2026-12-22.json')],note='Fixed answer calibration, not factorial generation.'))
    for rr in b+c: rr['reserved_train_only_candidate']=True; rr['exclude_future_calibration_holdout']=True
    return dict(schema='v36_candidate_content_index_v1',candidate_index_frozen=True,scientific_train_frozen=False,corpus_frozen=False,human_gold=False,training_performed=False,holdout_touched=False,calibration_touched=False,
                admission_policy='No candidate admitted to scientific Train. Distinct content lock, not human-gold/role assignment. Technical and machine-provisional records preserved separately.',
                A=dict(roots=a,authored_cases=65,provisional_roots=14,live_generation_8_on_existing_A005_roots=artifact('evidence/v36_a_transfer_annotation_partial_2026-12-22.json'),S0_technical_fixture=artifact('fixtures/task_a_train_s0.json')),
                known_seen_exclusion=artifact(DENYLIST), A_row_registry=artifact('evidence/v36_a_candidate_registry_2026-12-23.json'), machine_agreement=artifact('evidence/v36_machine_agreement_2026-12-23.json'),
                B=dict(roots=b,independent_provenance_verified=False),C=dict(roots=c,original_factorial_inconclusive=True),
                gates={'source_lineage_and_rights_verified':False,'human_gold_and_blind_arbitration':False,'historical_full_runner_T01_T22_verified':False,'actual_split_manifest_and_nonoverlap_verified':False,'scientific_acceptance':False},
                blockers=['Preserve A slot/qualifier/quotation disagreements and explicit null mapping; actual human annotation deferred by owner.', 'B exact oracle validated but local outputs show baseline drift and off-grid; behavior metrics distinct from content admission; no scientific inference over shared synthetic roots.', 'C unresolved fidelity/retention judgments and original C effect envelopes include zero; prospective calibration is not a new experiment.', 'Historical full T01-T22 runner unavailable/unconfirmed; independent tests do not establish original suite.', 'No validated independently sourced representative Train/Calibration/Holdout split; no access/touch to Holdout.'])

def validate(p):
    if not p['candidate_index_frozen'] or any(p[k] for k in ('scientific_train_frozen','corpus_frozen','human_gold','training_performed','holdout_touched','calibration_touched')):raise ValueError('bad admission state')
    roots=[r for k in ('A','B','C') for r in p[k]['roots']]
    if len(set(r['root'] for r in roots))!=len(roots) or any(r['admitted'] or not r['exclude_future_calibration_holdout'] for r in roots):raise ValueError('invalid root/admission')
    if any(p['gates'].values()):raise ValueError('unverified gate')
    for rr in roots:
        for a in rr['artifacts']:
            if artifact(a['path'])!=a:raise ValueError('artifact mismatch')
    for a in (p['A']['live_generation_8_on_existing_A005_roots'],p['A']['S0_technical_fixture']):
        if artifact(a['path'])!=a:raise ValueError('artifact mismatch')
    if load(DENYLIST)!=make_denylist(a_roots()):raise ValueError('denylist mismatch')
    if p!=packet():raise ValueError('content inventory mismatch')
    return True

if __name__=='__main__':
    d=packet();validate(d); dst=BASE/'evidence'/'v36_candidate_content_index_2026-12-23.json'
    with dst.open('x',encoding='utf8') as f:json.dump(d,f,ensure_ascii=True,indent=2);f.write('\n')
    print('14 provisional A roots, 65 authored A cases, 4 technical B roots, 5 technical C roots; no scientific admission')


