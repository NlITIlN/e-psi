"""Prepare, never dispatch, exact limited two-source reviewer plan."""
from pathlib import Path
import hashlib,json
from development_handoff_matrix_dev171 import R,read_pin,PINS,sha,canonical,req
D=Path(__file__).resolve().parent
PROVIDERS=('Gemini AI Studio','Qwen','DeepSeek')
DOSSIER_INSTRUCTION=("Source check only. Compare the supplied own-word aggregate summary with the cited dated official publication. "
"Report separately any factual mismatch, missing qualifier, scope/date/unit ambiguity, and any source availability issue. "
"Do not infer exact hidden amounts or use a newer release as a substitute. Report unavailable if you cannot access the specified publication. "
"Do not classify any answer or make a legal or scientific-admission decision.")
CLAIM_INSTRUCTION=("Classify only this single statement against the supplied closed dossier, not outside knowledge. "
"Use faithful (the dossier/explicit assumptions entail it), contradiction (they entail its negation), "
"unsupported (neither entailed), or invalid (the dossier's asserted premises are inconsistent or uninterpretable). "
"Distinguish reported values, displayed arithmetic, actual unknown quantities, and assumptions explicitly made only for a hypothetical check. "
"Give the label and a concise independently reasoned justification. If uncertain, say why. No web search or tools are needed.")
def scoped_id(kind,base):
    return sha(canonical(['dev172',kind,base]))[:24]
def report():
    inv=read_pin(list(PINS)[1]);r=read_pin(list(PINS)[4])
    roots={a['root']:a for a in inv['candidates'][-2:]}
    scopes={s['challenge_id']:s for s in r['challenge_scopes']}
    req(len(scopes)==4 and {s['root'] for s in scopes.values()}==set(roots),'source scope')
    source=[];claim=[];join=[]
    for cid,s in scopes.items():
        a=roots[s['root']];p=[x for x in r['local_prompt_only'] if x['challenge_id']==cid]
        req(len(p)==3 and len({x['dossier'] for x in p})==1,'one dossier per challenge')
        dossier=p[0]['dossier'];req(sha(dossier.encode())==s['dossier_sha256'],'dossier hash')
        sid=scoped_id('source',cid)
        payload=dict(review_id=sid,instruction=DOSSIER_INSTRUCTION,source_url=a['originals'][0]['url'],source_version=a['version'],dossier=dossier)
        source.append(dict(payload=payload,payload_sha256=sha(canonical(payload))))
        for x in p:
            pid=scoped_id('claim',x['row_id'])
            payload=dict(review_id=pid,instruction=CLAIM_INSTRUCTION,dossier=dossier,statement=x['statement'])
            claim.append(dict(payload=payload,payload_sha256=sha(canonical(payload))))
            join.append(dict(review_id=pid,source_review_id=sid,internal_row_id=x['row_id'],internal_challenge_id=cid,source_scope_sha256=a['scope_sha256']))
    source.sort(key=lambda x:x['payload']['review_id']);claim.sort(key=lambda x:x['payload']['review_id']);join.sort(key=lambda x:x['review_id'])
    req(len({x['payload']['review_id'] for x in source+claim})==16,'unique receipt IDs')
    for x in source+claim:
        req(not set(x['payload'])&{'expected_author_label','author_key','rationale','challenge_id','scope_sha256'},'no internal metadata')
    req(all('source_url' not in x['payload'] for x in claim),'closed claim review distinct')
    return dict(schema='v36_dev172_two_source_review_preparation_v1',scope='local-only preparation; no dispatch authorization or actual material-use clearance. Method-development/evaluation only.',providers=list(PROVIDERS),source_checks=source,claim_checks=claim,private_join=join,source_packet_sha256=sha(canonical(source)),claim_packet_sha256=sha(canonical(claim)),join_sha256=sha(canonical(join)),source_check_count=4,claim_check_count=12,planned_max_submissions=48,submission_protocol='each individual payload separately; fresh conversation per payload, no author key or class balance disclosed; source checks and closed claim checks separate; preserve all outputs and disagreements; no retries of successful outputs or preference-feedback selection',model_training=False,scientific_admission=False,human_reference=False,independence_verified=False,material_use_clearance=False,owner_approved_exact_scope=False,dispatch_authorized=False,actual_submissions=0,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
