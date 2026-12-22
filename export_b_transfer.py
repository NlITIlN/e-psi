"""Validate complete B transfer receipt; preserve raw response bytes and distinct family summaries."""
import base64,hashlib,json,re
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from b_transfer_reference import ROOTS,B_ARMS,FAMILIES,oracle,diagnostic
PRE='c0cf3164eb8f53c71c4051d98dbb1ac24fa68496'
RUNS={'1.7b':'probe-btransfer-1.7b-0819cbe4ef32d8abb387d51894f612ab','8b':'probe-btransfer-8b-a4ab4c7e8f9c58950f4597c5ca5b1bd4'}
REF='56c5d9fa8f1ae20154b97d1caf1c17c968a054f0b20ba0145692c3ebe748e602'

def sha(x):return hashlib.sha256(x).hexdigest()
def read(p):return json.loads(p.read_bytes())
def describe(root,rows):
    v={x['arm']:F(x['value']) for x in rows};prior=FAMILIES[root]['prior']; ctl=[v[k] for k in ('C1','C2','C3')]
    return dict(observed=len(rows),grid=sum(x['grid_valid'] for x in rows),correct=sum(x['correct'] for x in rows),mae=str(sum(abs(F(x['value'])-F(x['oracle_grid'])) for x in rows)/len(rows)),control_values=[str(x) for x in ctl],mean_control_error=str(sum(ctl)/3-prior),logit=diagnostic(root,v))

def export(root):
    oldpath=root/'e-psi'/'evidence'/'v36_b_grammar_2026-12-22.json'; old={r['metadata']['model']:r for r in read(oldpath)['runs']}
    result=dict(preregistered_commit=PRE,scope='technical_train_only',empirical_independence_claimed=False,acceptance_claimed=False,human_gold=False,baseline_sha256=sha(oldpath.read_bytes()),runs=[]);ids=set()
    for model,directory in RUNS.items():
        p=root/directory; metadata=read(p/'metadata.json'); plan=read(p/'plan.json');report=read(p/'report.json')
        assert metadata['model']==model and metadata['fixture_sha256']==REF and metadata['planned']==27
        assert (report['observed'],report['planned'],report['technical_stop'])==(27,27,False)
        assert [x['label'] for x in plan]==[x['label'] for x in report['rows']]==[r+':'+k for r in ROOTS for k in B_ARMS]
        baseline=old[model]['metadata']; metadata['command']=[a.replace(str(root),'<workspace>') for a in metadata['command']]
        for k in ('model_sha256','runtime','grammar','command'):assert metadata[k]==baseline[k],k
        rows=[]; byfamily=defaultdict(list)
        for q,r in zip(plan,report['rows']):
            assert q['dispatch_id']==r['dispatch_id'] and r['dispatch_id'] not in ids; ids.add(r['dispatch_id'])
            f,k,exact,grid,lr=oracle(q['payload']['messages'][0]['content']); assert q['label']==f+':'+k
            ref=old[model]['rows'][0]['request']; assert {x:v for x,v in q['payload'].items() if x!='messages'}=={x:v for x,v in ref.items() if x!='messages'}
            assert len(q['payload']['messages'])==1 and q['payload']['messages'][0]['role']=='user'
            raw=(p/(r['dispatch_id']+'-http.json')).read_bytes(); resp=json.loads(raw); choice=resp['choices'][0]
            assert choice['message']['content']==r['raw_text'] and choice['finish_reason']=='stop' and resp['usage']['prompt_tokens_details']['cached_tokens']==0
            assert r['status']=='ok' and r['details']['technical_flags']==[] and r['details']['view']['think_nonempty_chars']==0
            body=r['details']['view']['answer_body'].strip();assert re.fullmatch(r'Probability: (?:0\.[0-9]{2}|1\.00)',body); value=F(body.split(': ')[1])
            row=dict(root=f,arm=k,dispatch_id=r['dispatch_id'],request=q['payload'],observation=r,http=dict(base64=base64.b64encode(raw).decode(),sha256=sha(raw)),value=str(value),oracle_exact=str(exact),oracle_grid=str(grid),lr=str(lr),grid_valid=value%F(1,20)==0,correct=value==grid)
            rows.append(row);byfamily[f].append(row)
        result['runs'].append(dict(directory=directory,metadata=metadata,server_log_sha256=sha((p/'server.log').read_bytes()),server_props=read(p/'server_props.json'),rows=rows,summaries={f:describe(f,byfamily[f]) for f in ROOTS}))
    assert len(ids)==54
    return result
if __name__=='__main__':
    import sys
    root=Path(sys.argv[1]).resolve(); d=export(root); dst=root/'e-psi'/'evidence'/'v36_b_transfer_2026-12-22.json'
    with dst.open('x',encoding='utf8') as fp:json.dump(d,fp,ensure_ascii=True,indent=2,allow_nan=False);fp.write('\n')
    for run in d['runs']:
        print(run['metadata']['model']);
        for f,s in run['summaries'].items():print(f,[r['value'] for r in run['rows'] if r['root']==f],s['grid'],s['correct'],s['mean_control_error'],s['logit']['status'])
