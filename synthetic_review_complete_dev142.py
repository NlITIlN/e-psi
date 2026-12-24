"""Dev142: finalize three fictional reviewer receipts; preserve historical partial receipt."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,sys
D=Path(__file__).resolve().parent
R=D if (D/'evidence').is_dir() else D.parent/'e-psi'
G=D/'evidence/v36_dev142_gemini_final_rendered.json' if (D/'evidence').is_dir() else D/'v36_dev142_gemini_final_rendered.json'
PINS={
'evidence/v36_dev140_partial_reviewer_receipt.json':'50e4c39adde69f7c1a5f209ee8a9e6230cff8149ee72d673c8f69528fda3cdd3',
'evidence/v36_dev140_partial_review_witness.json':'18ea65ebb3ae5d8086fbb84025fb913f58f974d7d41a61743e8397e254b3bc05',
}
GPIN='686779c6cdd46633264c69bdcfe563f42e54252cb105760342c55a97bc70eb71'
PROMPT='bb46f3b63052b1ccf372836b3936bb624638d2756d038a56272423b7f83b4ced'
KEY='8b1b720555304caaec8dab61fcfc436cd5014fa6ff7429f9b3b9d1ed6d1c3a1a'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def read_pin(path,expected):
    b=path.read_bytes();req(sha(b)==expected,'pin mismatch '+path.name);return json.loads(b)
def exact_checks():
    # Concrete hypothetical rounding worlds, not inferred hidden values.
    worlds=[(F('17.4'),F('24.4')),(F('17.3'),F('24.3'))]
    for a,b in worlds:
        req((round(a),round(b),round(a+b))==(17,24,42),'rounding world')
    req(worlds[0]!=worlds[1],'distinct worlds')
    ratios=[F(15,620),F(25,620)]
    trunc=[F(int(x*100),100) for x in ratios]
    rnd=[round(x,2) for x in ratios]
    req(trunc==rnd==[F('0.02'),F('0.04')],'nonidentified round/truncature')
    req([F(15,40),F(25,40)]!=rnd,'dictionary shares')
    return dict(rounding_worlds=[list(map(str,x)) for x in worlds],rounding_convention_identified=False,
        latent_amount_identified=False,eligible_event_rates=list(map(str,ratios)),truncation_values=list(map(str,trunc)),round_to_nearest_values=list(map(str,rnd)),dictionary_shares=[str(F(15,40)),str(F(25,40))],derivation_identified=False)
def report():
    prior=read_pin(R/list(PINS)[0],PINS[list(PINS)[0]])
    witness=read_pin(R/list(PINS)[1],PINS[list(PINS)[1]])
    third=read_pin(G,GPIN)
    packet=json.loads((R/'evidence/v36_dev139_fictional_review_packet.json').read_bytes())
    req(sha(packet['prompt'].encode())==packet['prompt_sha256']==PROMPT==prior['prompt_sha256']==third['prompt_sha256'],'identical prompt binding')
    req(sha(canonical(packet['key']))==packet['key_sha256']==KEY,'author key binding')
    req(prior['reviewers'][2]['status']=='submitted_still_streaming_at_last_check' and prior['reviewers'][2]['labels'] is None,'prior unresolved state')
    req(third['name']=='Gemini Neon' and third['status']=='complete' and third['mode']=='Extra High','third completion')
    reviewers=prior['reviewers'][:2]+[third]; scores={}
    for x in reviewers:
        req(set(x['labels'])==set(packet['key']),'missing/extra reviewer IDs')
        req(all(v in ('supported','contradicted','unsupported') for v in x['labels'].values()),'invalid label')
        scores[x['name']]=sum(x['labels'][k]==v for k,v in packet['key'].items())
    req(scores=={'Qwen4-Max':24,'DeepSeek':24,'Gemini Neon':24},'observed label agreement')
    req(witness['observed_judgments']==48 and witness['planned_judgments']==72 and witness['snapshot_witness']['period_union_upper'] is None,'prior witness binding')
    return dict(schema='v36_dev142_complete_fictional_review_v1',prior_receipts=PINS,gemini_receipt_sha256=GPIN,prompt_sha256=PROMPT,key_sha256=KEY,
        reviewers=reviewers,reviewer_label_agreement=scores,observed_judgments=72,planned_judgments=72,author_labels_unchanged=True,
        reason_corrections=[dict(reviewer='Qwen4-Max',id='x04',issue='102..277 bounds only snapshot union, not the full-period union',label_retained='unsupported'),dict(reviewer='Qwen4-Max',id='s78',issue='repeat records are possible rather than established',label_retained='supported')],
        wording_flags=[dict(id='h19',reviewers=['Qwen4-Max','Gemini Neon'],issue='displayed sum may mean printed subtotal rather than arithmetic sum',prospective_wording='The sum of the displayed monthly values is 41 thousand units, while the displayed subtotal is 42 thousand.',label_retained='supported')],
        exact_checks=exact_checks(),scope='fictional diagnostic only, does not independently validate Dev138 source-derived draft; labels are distinct from reasons',
        independent_semantic_review_of_dev138=False,scientific_admission=False,independence_verified=False,human_reference=False,model_training=False,calibration_access=False,holdout_access=False,new_model_under_test_calls=0)
if __name__=='__main__':print(json.dumps(report(),indent=2,sort_keys=True))
