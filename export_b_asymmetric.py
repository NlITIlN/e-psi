"""Read and validate the two predeclared asymmetric B experiment blocks."""
import base64, copy, hashlib, json
from fractions import Fraction as F
from pathlib import Path
from bc_candidate_reference import b_oracle, B_ARMS
from b_asymmetric_reference import logit_diagnostic, exact as independent_exact

PRE='79a3f7d62d8e04de64d4213a7d728f2c9849df51'
RUNS={('0.60','1.7b'):'probe-basymmetric-1.7b-b3839008a276003108947a63c9b72f7c',('0.60','8b'):'probe-basymmetric-8b-eb9d44edd30d8903201ff10f18b3d079'}

def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(path): return json.loads(path.read_bytes())
def norm_request(payload,prior):
    p=copy.deepcopy(payload); s=p['messages'][0]['content']; needle=f'Prior P(H) = {prior}.'
    if s.count(needle)!=1: raise ValueError('prior line must be unique')
    assert s.count("P(authentic positive | H) = 0.75.")==s.count("P(authentic positive | not H) = 0.10.")==1
    p['messages'][0]['content']=s.replace("P(authentic positive | H) = 0.75.","P(authentic positive | H) = 0.80.").replace("P(authentic positive | not H) = 0.10.","P(authentic positive | not H) = 0.20.")
    return p

def describe(rows, old):
    values={r['label']:F(r['value']) for r in rows}
    oldv={r['label']:F(r['strict']['value']) for r in old['rows']}
    out=dict(strict_valid=len(rows),grid_valid=sum(r['grid_valid'] for r in rows),correct=sum(r['correct'] for r in rows),mae=str(sum(abs(F(r['value'])-F(r['oracle_grid'])) for r in rows)/len(rows)),paired_delta={k:str(v-oldv[k]) for k,v in values.items()},control_mean=str(sum(values[k] for k in ('C1','C2','C3'))/3))
    prior=F(rows[0]['prior']); out['control_error']=str(F(out['control_mean'])-prior)
    if all(r['grid_valid'] and 0<F(r['value'])<1 for r in rows):
        out['logit_diagnostic']=logit_diagnostic(values)
    else: out['logit_diagnostic']=None
    return out

def export(root):
    oldpath=root/'e-psi'/'evidence'/'v36_b_grammar_2026-12-22.json'; old={x['metadata']['model']:x for x in read(oldpath)['runs']}
    result={'preregistered_commit':PRE,'baseline_sha256':sha(oldpath.read_bytes()),'scope':'technical_train_only','all_calls_independent':False,'acceptance_claimed':False,'runs':[]}; ids=set()
    for (prior,model),name in RUNS.items():
        p=root/name; m=read(p/'metadata.json'); report=read(p/'report.json'); plan=read(p/'plan.json'); base=old[model]
        assert (m['prior'],m['model'])==(prior,model) and (report['observed'],report['planned'],report['technical_stop'])==(9,9,False)
        assert [x['label'] for x in plan]==list(B_ARMS) and [x['label'] for x in report['rows']]==list(B_ARMS)
        for k in ('fixture_sha256','model_sha256','runtime','grammar'):
            assert m[k]==base['metadata'][k],k
        m['command']=[a.replace(str(root),'<workspace>') for a in m['command']]
        assert m['command']==base['metadata']['command']
        rows=[]
        for q,r,oldrow in zip(plan,report['rows'],base['rows']):
            assert q['label']==r['label']==oldrow['label'] and q['dispatch_id']==r['dispatch_id'] and r['dispatch_id'] not in ids
            assert norm_request(q['payload'],prior)==oldrow['request']
            ids.add(r['dispatch_id']); http=p/(r['dispatch_id']+'-http.json'); raw=http.read_bytes(); response=json.loads(raw); choice=response['choices'][0]
            assert choice['message']['content']==r['raw_text'] and choice['finish_reason']=='stop' and response['usage']['prompt_tokens_details']['cached_tokens']==0
            assert r['status']=='ok' and r['details']['technical_flags']==[] and r['details']['view']['think_nonempty_chars']==0
            body=r['details']['view']['answer_body'].strip(); import re
            assert re.fullmatch(r'Probability: (?:0\.[0-9]{2}|1\.00)',body)
            value=F(body.split(': ')[1]); exact,grid,lr=b_oracle(q['payload']['messages'][0]['content'])
            assert exact==independent_exact(r['label'])
            rows.append(dict(label=r['label'],prior=prior,dispatch_id=r['dispatch_id'],request=q['payload'],observation=r,http=dict(base64=base64.b64encode(raw).decode(),sha256=sha(raw)),value=str(value),oracle_exact=str(exact),oracle_grid=str(grid),lr=str(lr),grid_valid=value%F(1,20)==0,correct=value==grid))
        result['runs'].append(dict(directory=name,metadata=m,server_log_sha256=sha((p/'server.log').read_bytes()),server_props=read(p/'server_props.json'),rows=rows,summary=describe(rows,base)))
    assert len(ids)==18
    return result

if __name__=='__main__':
    import sys
    root=Path(sys.argv[1]).resolve(); data=export(root)
    target=root/'e-psi'/'evidence'/'v36_b_asymmetric_2026-12-22.json'
    target.write_text(json.dumps(data,ensure_ascii=True,indent=2,allow_nan=False)+'\n',encoding='utf8')
    for r in data['runs']:
        print(r['metadata']['prior'],r['metadata']['model'],[x['value'] for x in r['rows']],r['summary'])

