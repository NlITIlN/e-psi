"""Freeze and separate fictional prompt from private author key; no real source content."""
import json,hashlib
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parent
P=R/'evidence/v36_dev139_synthetic_semantic_calibration.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def build():
    d=json.loads(P.read_bytes());ds=d['dossiers']
    req([x['id'] for x in ds]==['M'+str(i) for i in range(1,9)],'dossier order')
    pro=[];key={}
    for x in ds:
        req(len(x['items'])==3 and {t['key'] for t in x['items']}=={'supported','contradicted','unsupported'},'key distribution')
        pro.append(dict(id=x['id'],text=x['text'],items=[dict(id=t['id'],claim=t['claim']) for t in x['items']]))
        for t in x['items']:
            req(t['id'] not in key,'duplicate id');key[t['id']]=t['key']
    req(len(key)==24,'case count')
    req(89+119==208 and F(15,40)==F(3,8) and F(25,40)==F(5,8) and 310+60+74+35==479 and 90+85+102==277 and 17+24==41 and F(4500,1500)==3 and F(4500,1600)==F(45,16),'arithmetic')
    header=('This is a fictional reasoning and source-reading calibration exercise, not model training. Use only the invented dossier for each claim. Classify each claim as supported (follows from supplied facts or arithmetic), contradicted (incompatible with supplied facts), or unsupported (the dossier does not establish it, but it is not directly contradicted). For a conflict between editions, distinguish a reported number from a computed one. Return all 24 IDs with exactly one label and a short reason; if ambiguous, mark the ambiguity separately without guessing. No external research.\n\n')
    text=header+'\n\n'.join(x['id']+': '+x['text']+'\n'+'\n'.join(t['id']+': '+t['claim'] for t in x['items']) for x in pro)
    return dict(schema='v36_dev139_fictional_review_packet_v1',source_sha256=sha(P.read_bytes()),prompt=text,prompt_sha256=sha(text.encode()),key=key,key_sha256=sha(canonical(key)),fictional=True,model_training=False,scientific_admission=False,independence_verified=False,human_reference=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(build(),indent=2,sort_keys=True))
