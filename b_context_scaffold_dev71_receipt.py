"""Dev71 matched context/scaffold diagnostic. Raw HTTP is authoritative."""
from collections import Counter
import base64
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import BASE, MODELS, canonical, sha, strict_json, from_http
from b_report_identification_dev45_receipt import outcome
import b_context_scaffold_dev71_plan as p

OUT=BASE/'evidence/v36_b_context_scaffold_dev71_actual.json'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):return strict_json(path.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def unwire(w):
    b=base64.b64decode(w['base64'],validate=True);require(sha(b)==w['sha256'],'wire digest');return b
def projection(rows,model):
    return [dict(label=r['root']+':'+r['context']+':'+r['scaffold']+':'+r['state'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in rows if r['model']==model]
def summarize(rows,keys,obs):
    k={r['dispatch_id']:r for r in keys};require(set(obs)<=set(k),'unexpected observation')
    out=[];by={};groups={}
    for r in rows:
        i=r['dispatch_id'];o=outcome(obs.get(i),k[i]);x=dict(dispatch_id=i,model=r['model'],context=r['context'],scaffold=r['scaffold'],state=r['state'],**o)
        out.append(x);by[(r['model'],r['context'],r['scaffold'],r['state'])]=x
        c=groups.setdefault(':'.join((r['model'],r['context'],r['scaffold'])),Counter())
        c.update(planned=1,observed=int(i in obs),qualified=int(o['kind'] is not None),identification_match=int(o['identification_match'] is True),strict_match=int(o['required_match'] is True),unresolved=int(o['required_match'] is None))
    pairs=[]
    for model in MODELS:
        for state in p.STATES:
            for factor,levels,helds in [('context',('abstract','familiar'),p.SCAFFOLDS),('scaffold',('unassisted','formula'),p.CONTEXTS)]:
                for held in helds:
                    a,b=[by[(model,v,held,state) if factor=='context' else (model,held,v,state)] for v in levels]
                    aa,bb=a['required_match'],b['required_match']
                    pairs.append(dict(model=model,state=state,factor=factor,held=held,from_id=a['dispatch_id'],to_id=b['dispatch_id'],from_strict=aa,to_strict=bb,strict_delta=int(bb)-int(aa) if aa is not None and bb is not None else None,grid_delta=str(F(b['abs_grid'])-F(a['abs_grid'])) if a['abs_grid'] is not None and b['abs_grid'] is not None else None))
    return dict(rows=out,groups={g:dict(c) for g,c in groups.items()},pairs=pairs,scientific_acceptance=False,independence_claimed=False,imputed=False)
def collect(root):
    rows,keys,m=[read(x) for x in (p.PLAN,p.KEY,p.MANIFEST)];p.validate(rows,keys,m)
    runner=BASE/'run_b_context_scaffold_dev71_windows.py'
    allruns=[]; obs={}
    for model in MODELS:
        dirs=list(root.glob('probe-b71context-'+model+'-*'));require(len(dirs)==1,'one run folder per model')
        d=dirs[0];meta=read(d/'metadata.json');report=read(d/'report.json')
        require(meta['model']==model and meta['runner_sha256']==sha(runner.read_bytes()) and meta['fixture_sha256']==m['plan_sha256'] and meta['planned']==12,'metadata')
        require(meta['grammar']==p.GRAMMAR and meta['acceptance_claimed'] is False,'grammar or scope')
        expected=projection(rows,model);require(read(d/'plan.json')==expected,'plan binding')
        seen=report['rows'];require(report['planned']==12 and report['observed']==len(seen)<=12,'count')
        require(report['not_observed']==[x['label'] for x in expected[len(seen):]],'missing order')
        captures=[]
        for q,o in zip(expected,seen):
            i=q['dispatch_id'];require(o['dispatch_id']==i and o['label']==q['label'] and i not in obs,'row identity')
            require(o==read(d/(i+'-result.json')),'row data')
            path=d/(i+'-http.json');raw=path.read_bytes() if path.exists() else None
            if raw is not None:
                parsed=from_http(dict(case_id=i,payload=q['payload']),raw)
                msg=strict_json(raw)['choices'][0]['message']
                require(parsed['text']==o['raw_text'],'raw body binding')
                if msg.get('reasoning_content') or o['details']['technical_flags']:
                    parsed=dict(parsed,status='technical_error',reason='runner_flag_or_reasoning')
            else:
                require(o['status']!='ok','missing success wire')
                parsed=dict(case_id=i,status='technical_error',text=o['raw_text'],reason=o['status'])
            obs[i]=parsed;captures.append(dict(dispatch_id=i,wire=wire(raw) if raw is not None else None,record=o))
        allruns.append(dict(model=model,metadata=dict(meta,command=[a.replace(str(root),'<workspace>') for a in meta['command']]),report=report,rows=captures))
    return dict(schema='v36_b71_context_scaffold_actual_v1',manifest_sha256=sha(p.MANIFEST.read_bytes()),runner_sha256=sha(runner.read_bytes()),runs=allruns,summary=summarize(rows,keys,obs),scientific_acceptance=False,independence_claimed=False,model_training=False)
if __name__=='__main__':
    raw=canonical(collect(BASE.parent));OUT.open('xb').write(raw);print(sha(raw))
