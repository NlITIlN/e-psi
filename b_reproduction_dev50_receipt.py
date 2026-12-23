"""B50 raw replay receipt and same-key comparison. No imputation or pooled accuracy."""
from collections import Counter
from pathlib import Path
import importlib, json, hashlib
from fractions import Fraction as F
from b_runner_dev01 import canonical,sha
from b_report_identification_dev45_receipt import read,wire,unwire,require,parse,outcome
from run_b_reproduction_dev50_windows import REPO,ROOT,OUT,STEMS,MODELS,plan,command
MANIFEST=REPO/'evidence/v36_b_reproduction_dev50_manifest.json'
MSHA='4547acf08962ef8dbcdbe8d97bd33a39a98b5f4cfd7998c6983a6215809f54d5'
PATH=REPO/'evidence/v36_b_reproduction_dev50_receipt.json'
def inputs():
    require(sha(MANIFEST.read_bytes())==MSHA,'manifest hash');m=read(MANIFEST)
    require(m['planned']==120 and [a['arm'] for a in m['arms']]==list(STEMS),'manifest roster')
    arms={}
    for arm in m['arms']:
        stem=arm['arm'];mod=importlib.import_module('b_'+stem+'_receipt')
        require(sha(mod.PATH.read_bytes())==arm['receipt_sha256'],'original receipt hash')
        old=mod.replay(read(mod.PATH));key={k['dispatch_id']:k for k in read(mod.KEY)}
        pm=read(mod.PLAN);planrows={q['dispatch_id']:q for q in pm}
        require(sha(mod.PLAN.read_bytes())==arm['plan_sha256'],'original plan hash')
        arms[stem]=(mod,old,key,planrows,arm)
    return m,arms
def compare_row(stem,mod,q,k,old,new):
    a=old['parsed']; b=new['parsed'] if new else None
    decoder=getattr(mod,'decode',lambda o:o)
    ox=outcome(decoder(a),k); nx=outcome(decoder(b),k)
    paired=ox['kind'] is not None and nx['kind'] is not None
    return dict(arm=stem,dispatch_id=q['dispatch_id'],model=q['model'],seed=q['seed'],state=q['state'],query=q['query'],
        reference_exact=k['exact'],reference_grid=k['grid'],original=ox,reproduced=nx,paired_qualified=paired,
        raw_answer_byte_equal=a['text'].encode('utf-8')==b['text'].encode('utf-8') if paired else None,
        decoded_mode_equal=ox['kind']==nx['kind'] if paired else None,
        decoded_value_equal=ox['value']==nx['value'] if paired and ox['kind']==nx['kind']=='numeric' else None,
        decoded_semantic_equal=(ox['kind'],ox['value'])==(nx['kind'],nx['value']) if paired else None,
        strict_equal=ox['required_match']==nx['required_match'] if paired else None)
def summary(rows):
    groups={};pairs={}
    for r in rows:
        g=groups.setdefault(r['arm']+':'+r['model'],Counter());g['planned']+=1
        g['qualified']+=r['paired_qualified'];g['observed']+=r['reproduced']['status']!='not_observed'
        g['raw_equal']+=r['raw_answer_byte_equal'] is True;g['mode_equal']+=r['decoded_mode_equal'] is True
        g['semantic_equal']+=r['decoded_semantic_equal'] is True;g['strict_equal']+=r['strict_equal'] is True
        g['original_strict']+=r['original']['required_match'] is True;g['reproduced_strict']+=r['reproduced']['required_match'] is True
        g['original_mode']+=r['original']['identification_match'] is True;g['reproduced_mode']+=r['reproduced']['identification_match'] is True
        pairs.setdefault((r['arm'],r['model'],r['seed'],r['state']),{})[r['query']]=r
    p=[]
    for (arm,model,seed,state),rr in sorted(pairs.items()):
        h,n=rr['H'],rr['not H'];prior=F(3,5) if arm=='prior_value_dev49' else F(2,5)
        item=dict(arm=arm,model=model,seed=seed,state=state)
        for tag in ('original','reproduced'):
            a,b=h[tag],n[tag]
            v=(F(a['value']),F(b['value'])) if a['kind']==b['kind']=='numeric' else None
            ref=(F(h['reference_grid']),F(n['reference_grid'])) if h['reference_grid'] is not None else None
            item[tag]=dict(sum=str(sum(v)) if v is not None else None,prior_vector_equal=v==(prior,1-prior) if v is not None else None,
                swapped_reference_equal=v==ref[::-1] if v is not None and ref is not None else None,
                pair_correct=(a['required_match'] and b['required_match']) if a['kind'] is not None and b['kind'] is not None else None)
        p.append(item)
    return dict(groups={k:dict(v) for k,v in groups.items()},rows=rows,pairs=p,scientific_acceptance=False,independence_claimed=False,imputed=False)
def replay(receipt):
    m,arms=inputs();require(receipt['manifest_sha256']==MSHA and receipt['preflight']==m['runtime'],'preflight binding')
    mapped={(r['arm'],r['model']):r for r in receipt['runs']};require(len(mapped)==len(receipt['runs']),'duplicate run')
    results=[]
    for stem,(mod,old,key,qrows,arm) in arms.items():
        for tag in MODELS:
            baseline=next(r for r in old['runs'] if r['metadata']['model']==tag)
            oldrows=baseline['rows'];rr=mapped.pop((stem,tag),None)
            if rr:
                mm=rr['metadata'];require(mm['model']==tag and mm['arm']==stem and mm['repeat'] is True and mm['planned']==12,'run meta')
                require(mm['command']==baseline['metadata']['command'] and mm['runtime']==m['runtime']['runtime'] and mm['model_sha256']==m['runtime']['model_hashes'][tag] and mm['fixture_sha256']==arm['plan_sha256'],'run command binding')
                require([x['dispatch_id'] for x in rr['rows']]==[x['dispatch_id'] for x in oldrows[:len(rr['rows'])]],'run row order')
            for j,oldrow in enumerate(oldrows):
                i=oldrow['dispatch_id'];q=qrows[i];row=rr['rows'][j] if rr and j<len(rr['rows']) else None
                if row:
                    require(row['request']==oldrow['request'] and row['observation']['dispatch_id']==i,'request binding')
                    parsed=parse(dict(dispatch_id=i,payload=q['payload']),row['observation'],unwire(row['raw_http']) if row['raw_http'] else None)
                    if row['http_error']:unwire(row['http_error'])
                    require(parsed==row['parsed'],'raw replay')
                results.append(compare_row(stem,mod,q,key[i],oldrow,row))
    require(not mapped,'unknown run')
    data=summary(results)
    require(len(results)==120,'roster')
    if 'summary' in receipt:require(data==receipt['summary'],'summary mismatch')
    return data
def collect(root=OUT):
    m,arms=inputs();pre=read(root/'preflight.json');require(pre==m['runtime'],'preflight drift')
    runs=[]
    for stem in STEMS:
        for tag in MODELS:
            d=root/(stem+'_'+tag)
            if not d.exists():continue
            meta=read(d/'metadata.json');q=read(d/'plan.json');orig=plan(stem,tag)[2];require(q==orig,'plan drift')
            report=read(d/'report.json') if (d/'report.json').exists() else None
            if report:
                obs=report['rows'];require(report['observed']==len(obs)<=12 and report['planned']==12 and report['not_observed']==[x['dispatch_id'] for x in q[len(obs):]],'report roster')
            else:
                obs=[]
                for x in q:
                    f=d/(x['dispatch_id']+'-result.json')
                    if not f.exists():break
                    obs.append(read(f))
            rows=[]
            for x,o in zip(q,obs):
                i=x['dispatch_id'];require(o==read(d/(i+'-result.json')) and i==o['dispatch_id'],'observed binding')
                f=d/(i+'-http.json');raw=f.read_bytes() if f.exists() else None
                e=d/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
                rows.append(dict(dispatch_id=i,request=x['payload'],observation=o,raw_http=wire(raw) if raw else None,http_error=wire(err) if err else None,parsed=parse(x,o,raw)))
            runs.append(dict(arm=stem,model=tag,metadata=meta,report_complete=report is not None,technical_stop=report['technical_stop'] if report else None,rows=rows,
                server_log_sha256=sha((d/'server.log').read_bytes()) if (d/'server.log').exists() else None))
    receipt=dict(schema='b50_same_host_reproduction_receipt_v1',manifest_sha256=MSHA,preflight=pre,runs=runs,scientific_acceptance=False,model_training=False)
    receipt['summary']=replay(receipt);return receipt
if __name__=='__main__':
    d=collect();raw=canonical(d);PATH.open('xb').write(raw);print(sha(raw),d['summary']['groups'])
