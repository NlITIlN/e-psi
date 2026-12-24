"""Local proposed attribution-bearing packet, never authorizes or sends external requests."""
from pathlib import Path
import json
from development_handoff_matrix_dev171 import R,sha,canonical,req,read_pin,PINS
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev172_source_review_preparation.json' if (D/'evidence').is_dir() else D/'v36_dev172_source_review_preparation.json'
PIN='16f420713eead924460e97b5526dd421a18703fbe61060c09a4908b97bf9b1ff'
ATTR={
'uk_dft_gb_road_traffic_estimates_series':"Source: UK Department for Transport, Road traffic estimates in Great Britain, 2025: Headline figures, updated 30 September 2026, retrieved 24 December 2026. Contains public sector information licensed under the Open Government Licence v3.0: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/. Own-word summary; calculations and hypothetical assumptions are the author's, not DfT's.",
'eurostat_env_wasmun_municipal_waste_series':"Source: Eurostat, 517 kg municipal waste per capita in 2024, published 30 March 2026, retrieved 24 December 2026. Own-word modified summary and author calculations; Eurostat is not responsible for the author's modifications or conclusions. Reuse notice: https://ec.europa.eu/eurostat/help/copyright-notice. No third-party image, logo or underlying dataset reproduced."}
PROVIDER_SCREEN={
'Gemini AI Studio':dict(policy='https://ai.google.dev/gemini-api/terms',effective='2026-03-23',observation='unpaid service input/output may be used for improvement, conditional paid/region handling; account applicability unverified',verified_no_training_for_exact_account=False),
'DeepSeek':dict(policy='https://cdn.deepseek.com/policies/en-US/deepseek-privacy-policy.html',effective='2026-02-10',observation='input collection and improvement/training clauses; opt-out rights may apply; exact account input/output handling unverified',verified_no_training_for_exact_account=False),
'Qwen':dict(policy='https://qwen.ai/privacypolicy',terms='https://qwen.ai/termsservice',effective=None,observation='public rendering no readable full current terms; data handling unverified',verified_no_training_for_exact_account=False)}
def report():
    b=P.read_bytes();req(sha(b)==PIN,'prior packet pin');prior=json.loads(b)
    inv=read_pin(list(PINS)[1]);roots={r['scope_sha256']:r for r in inv['candidates'][-2:]}
    links={j['source_review_id']:j['source_scope_sha256'] for j in prior['private_join']}
    claimlinks={j['review_id']:j['source_scope_sha256'] for j in prior['private_join']}
    def update(rows,relation,closed):
        out=[]
        for x in rows:
            old=x['payload'];req(sha(canonical(old))==x['payload_sha256'],'prior exact payload')
            r=roots[relation[old['review_id']]];attr=ATTR[r['root']]+' Publication: '+r['originals'][0]['url']
            p=dict(old,attribution=attr)
            if closed:p['instruction']+= " The citation is attribution only: do not retrieve or use the cited webpage to judge the closed dossier."
            out.append(dict(payload=p,payload_sha256=sha(canonical(p)),previous_payload_sha256=x['payload_sha256']))
        return out
    source=update(prior['source_checks'],links,False);claim=update(prior['claim_checks'],claimlinks,True)
    req(len(source)==4 and len(claim)==12 and prior['actual_submissions']==0,'scope')
    return dict(schema='v36_dev173_review_attribution_preflight_v1',prior_sha256=PIN,scope='local draft only; conditions and account handling remain unverified',source_checks=source,claim_checks=claim,private_join=prior['private_join'],source_packet_sha256=sha(canonical(source)),claim_packet_sha256=sha(canonical(claim)),provider_screen=PROVIDER_SCREEN,source_material_use_verified=False,owner_approved_exact_scope=False,approved_recipients=[],dispatch_authorized=False,actual_submissions=0,model_training=False,human_reference=False,scientific_admission=False,independence_verified=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
