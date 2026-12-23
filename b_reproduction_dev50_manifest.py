"""Freeze and independently replay wire receipts before B50 model dispatch."""
from pathlib import Path
import importlib, json
from hashlib import sha256
from run_b_reproduction_dev50_windows import ROOT,REPO,STEMS,MODELS,plan,command,preflight,require
PATH=REPO/'evidence/v36_b_reproduction_dev50_manifest.json'
def build():
    meta=preflight();arms=[]
    for stem in STEMS:
        mod=importlib.import_module('b_'+stem+'_receipt')
        old=mod.replay(mod.read(mod.PATH));runs=[]
        for tag in MODELS:
            m,kind,rows=plan(stem,tag)
            r=next(r for r in old['runs'] if r['metadata']['model']==tag)
            cmd=[a.replace(str(ROOT),'<workspace>') for a in command(m,tag)]
            require(r['metadata']['command']==cmd and r['metadata']['runtime']==meta['runtime'] and r['metadata']['model_sha256']==MODELS[tag][2],'original command or runtime mismatch')
            require(len(r['rows'])==12 and not r['technical_stop'],'historical completeness')
            require(all(x['dispatch_id']==q['dispatch_id'] and x['request']==q['payload'] and x['parsed']['status']=='ok' for q,x in zip(rows,r['rows'])),'historical payload/status mismatch')
            runs.append(dict(model=tag,command=cmd,dispatch_ids=[q['dispatch_id'] for q in rows]))
        arms.append(dict(arm=stem,plan_sha256=m.FIXTURE_SHA,receipt_sha256=sha256(mod.PATH.read_bytes()).hexdigest(),runs=runs))
    return dict(schema='b50_same_host_reproduction_v1',original_commit='7f23a16151583568f2ea851d4ebe394fe48ae6bd',
        planned=120,scope='same MSI, fresh server process per arm/model; independent replay implementation, not separate machine/runtime build',
        runtime=meta,arms=arms,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    data=build();raw=json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
    PATH.open('xb').write(raw);print(sha256(raw).hexdigest(),len(data['arms'])*24)
