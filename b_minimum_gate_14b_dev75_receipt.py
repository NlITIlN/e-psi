"""Dev75 append-only 14B operational gate. Raw HTTP is authoritative."""
from collections import Counter
import base64
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import BASE, canonical, sha, strict_json, from_http
from b_report_identification_dev45_receipt import outcome
import b_minimum_gate_14b_dev75_plan as p

OUT=BASE/'evidence/v36_b_minimum_gate_14b_dev75_actual.json'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):return strict_json(path.read_bytes())
def wire(b):return dict(base64=base64.b64encode(b).decode(),sha256=sha(b))
def unwire(w):
    b=base64.b64decode(w['base64'],validate=True);require(sha(b)==w['sha256'],'wire digest');return b
def projection(rows,model):
    return [dict(label=r['root']+':'+r['domain']+':'+r['item'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in rows if r['model']==model]
def summarize(rows,keys,obs):
    k={r['dispatch_id']:r for r in keys};require(set(obs)<=set(k),'unexpected observation')
    out=[];groups={};verdicts={}
    for r in rows:
        i=r['dispatch_id'];o=outcome(obs.get(i),k[i]);x=dict(dispatch_id=i,model=r['model'],item=r['item'],domain=r['domain'],state=r['state'],**o)
        out.append(x)
        c=groups.setdefault(':'.join((r['model'],r['domain'])),Counter())
        c.update(planned=1,observed=int(i in obs),qualified=int(o['kind'] is not None),identification_match=int(o['identification_match'] is True),strict_match=int(o['required_match'] is True),unresolved=int(o['required_match'] is None))
    for model in p.MODELS:
        rr=[r for r in out if r['model']==model];domains={dom:dict(groups[model+':'+dom]) for dom in p.DOMAINS};total=sum(r['required_match'] is True for r in rr);qualified=sum(r['kind'] is not None for r in rr);unknown=sum(r['required_match'] is True for r in rr if r['state']=='unknown')
        passed=total>=p.POLICY['total_min'] and all(g['strict_match']>=p.POLICY['per_domain_min'] for g in domains.values()) and unknown>=p.POLICY['unknown_min'] if qualified==24 else None
        errors=[F(r['abs_exact']) for r in rr if r['abs_exact'] is not None]
        verdicts[model]=dict(planned=24,observed=sum(r['dispatch_id'] in obs for r in rr),qualified=qualified,strict=total,mode=sum(r['identification_match'] is True for r in rr),unknown_strict=unknown,conditional_numeric_mae_exact=str(sum(errors)/len(errors)) if errors else None,numeric_error_count=len(errors),domains=domains,operational_pass=passed,scientific_admission=False)
    passing=[m for m in p.MODELS if verdicts[m]['operational_pass'] is True];complete=all(v['operational_pass'] is not None for v in verdicts.values())
    return dict(rows=out,groups={g:dict(c) for g,c in groups.items()},verdicts=verdicts,smallest_observed_passing=passing[0] if passing and complete else None,comparison_complete=complete,scientific_acceptance=False,independence_claimed=False,imputed=False)
def collect(root):
    rows,keys,m=[read(x) for x in (p.PLAN,p.KEY,p.MANIFEST)];p.validate(rows,keys,m)
    runner=BASE/'run_b_minimum_gate_14b_dev75_windows.py'
    allruns=[]; obs={}
    for model in p.MODELS:
        dirs=list(root.glob('probe-b75gate-'+model+'-*'));require(len(dirs)<=1,'at most one run folder per model')
        if not dirs:continue
        d=dirs[0];meta=read(d/'metadata.json');report=read(d/'report.json')
        require(meta['model']==model and meta['runner_sha256']==sha(runner.read_bytes()) and meta['fixture_sha256']==m['plan_sha256'] and meta['planned']==24,'metadata')
        require(meta['grammar']==p.GRAMMAR and meta['acceptance_claimed'] is False and meta['model_sha256']==p.ARTIFACTS[model]['sha256'] and meta['runtime_sha256']==p.RUNTIME['binary_sha256'],'grammar or scope')
        expected=projection(rows,model);require(read(d/'plan.json')==expected,'plan binding')
        seen=report['rows'];require(report['planned']==24 and report['observed']==len(seen)<=24,'count')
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
    summary=summarize(rows,keys,obs)
    for run in allruns:
        if run['report']['resource_guard'] or run['report']['technical_stop'] or run['report'].get('error'):
            summary['verdicts'][run['model']]['operational_pass']=None
    parent_summary=p.prior()['actual']['summary'];combined={**parent_summary['verdicts'],**summary['verdicts']}
    summary['comparison_complete']=all(v['operational_pass'] is not None for v in combined.values())
    summary['smallest_observed_passing']=next((m for m in combined if combined[m]['operational_pass'] is True),None) if summary['comparison_complete'] else None
    summary['combined_verdicts']=combined
    return dict(schema='v36_b75_minimum_gate_14b_actual_v1',parent_actual_sha256=p.PARENT_HASHES['actual'],manifest_sha256=sha(p.MANIFEST.read_bytes()),runner_sha256=sha(runner.read_bytes()),runs=allruns,summary=summary,scientific_acceptance=False,independence_claimed=False,model_training=False)
if __name__=='__main__':
    raw=canonical(collect(BASE.parent));OUT.open('xb').write(raw);print(sha(raw))
