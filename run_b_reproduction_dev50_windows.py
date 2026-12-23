"""Independent, one-time B45--B49 same-MSI replay. No oracle read until inference ends."""
from pathlib import Path
import argparse, importlib, json, os, secrets, socket, subprocess, sys, time
from urllib.request import Request
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from run_matched_windows import SERVER, MODELS, OPENER, BASE, digest, dump, think_view, flags_for
REPO=ROOT/'e-psi'
OUT=ROOT/'b45_b49_reproduction_v1'
STEMS=('report_identification_dev45','grammar_order_dev46','neutral_label_dev47','swapped_label_dev48','prior_value_dev49')
RUNTIME='version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64'
def require(x,msg):
    if not x: raise ValueError(msg)
def module(stem):
    require(stem in STEMS,'arm')
    return importlib.import_module('run_b_'+stem+'_windows')
def command(m,tag):
    name,alias,_=MODELS[tag]
    return [str(SERVER),'-m',str(ROOT/name),'--alias',alias,'--offline','--host','127.0.0.1','--port','17861',
            '--no-ui','--no-warmup','-ngl','0','-c','2048','-np','1','-t','4','-tb','4','-b','2048','-ub','512',
            '--seed','42','--reasoning','off','--reasoning-format','none','--no-cache-prompt','--cache-ram','0','--grammar',m.GRAMMAR]
def plan(stem,tag):
    m=module(stem); alias=MODELS[tag][1]
    kind={'report_identification_dev45':'b45identification','grammar_order_dev46':'b46order','neutral_label_dev47':'b47neutral','swapped_label_dev48':'b48swap','prior_value_dev49':'b49prior'}[stem]
    return m,kind,m.make_plan(kind,alias)
def preflight():
    versions=subprocess.run([str(SERVER),'--version'],capture_output=True,text=True,check=True)
    require((versions.stdout+versions.stderr).strip()==RUNTIME,'runtime mismatch')
    for tag,(name,alias,h) in MODELS.items(): require(digest(ROOT/name)==h,'model hash')
    for stem in STEMS:
        for tag in MODELS:
            m,kind,rows=plan(stem,tag)
            require(len(rows)==12 and len({r['dispatch_id'] for r in rows})==12,'plan roster')
            require(all(r['payload']['cache_prompt'] is False for r in rows),'cache')
    return dict(runtime=RUNTIME,binary_sha256=digest(SERVER),runtime_dlls={p.name:digest(p) for p in sorted(SERVER.parent.glob('*.dll'))},
                model_hashes={k:v[2] for k,v in MODELS.items()},runner_sha256=digest(Path(__file__)),
                source_runners={s:digest(Path(module(s).__file__)) for s in STEMS})
def run(stem,tag):
    m,kind,rows=plan(stem,tag); root=OUT/(stem+'_'+tag); root.mkdir()
    args=command(m,tag); key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))}
    env['LLAMA_API_KEY']=key
    dump(root/'plan.json',rows)
    dump(root/'metadata.json',dict(arm=stem,model=tag,runtime=RUNTIME,model_sha256=MODELS[tag][2],fixture_sha256=m.FIXTURE_SHA,
        command=[a.replace(str(ROOT),'<workspace>') for a in args],grammar=m.GRAMMAR,repeat=True,planned=12))
    with socket.socket() as sock: sock.bind(('127.0.0.1',17861))
    def request(endpoint,payload=None,timeout=5):
        h={'Authorization':'Bearer '+key}
        if payload is not None:h['Content-Type']='application/json'
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode('utf-8'),headers=h)
        with OPENER.open(req,timeout=timeout) as res:return res.read()
    seen=[];stopped=False
    with (root/'server.log').open('xb') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            cutoff=time.monotonic()+180
            while time.monotonic()<cutoff:
                if proc.poll() is not None:raise RuntimeError('server exited')
                try:
                    if json.loads(request('/health',timeout=2)).get('status')=='ok':break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('health timeout')
            models=json.loads(request('/v1/models'));require(any(x.get('id')==MODELS[tag][1] for x in models['data']),'alias')
            dump(root/'models.json',models)
            for row in rows:
                t=time.monotonic();i=row['dispatch_id'];status='error';raw=None;details={}
                try:
                    body=request('/v1/chat/completions',row['payload'],180)
                    (root/(i+'-http.json')).write_bytes(body)
                    res=json.loads(body);c=res['choices'][0];msg=c['message'];raw=msg.get('content')
                    details.update(finish_reason=c.get('finish_reason'),usage=res.get('usage'),timings=res.get('timings'))
                    if type(raw) is str:details['view']=think_view(raw,msg.get('reasoning_content'))
                    if c.get('finish_reason')=='length':status='truncated'
                    elif c.get('finish_reason')=='stop' and type(raw) is str and raw.strip():status='ok'
                except HTTPError as ex:
                    details['http_status']=ex.code;(root/(i+'-http-error.bin')).write_bytes(ex.read())
                except Exception as ex:details['error']=repr(ex)
                rec=dict(label=row['label'],dispatch_id=i,status=status,raw_text=raw)
                details['seconds']=time.monotonic()-t;details['technical_flags']=flags_for(rec,details)
                if status=='ok':
                    if res.get('model')!=MODELS[tag][1] or type(res.get('timings',{}).get('cache_n')) is not int or res['timings']['cache_n']!=0:details['technical_flags'].append('raw_binding_or_cache')
                    if not m.canonical_body(details.get('view',{}).get('answer_body'),kind):details['technical_flags'].append('grammar_output_contract')
                rec['details']=details;seen.append(rec);dump(root/(i+'-result.json'),rec)
                if details['technical_flags']:stopped=True;break
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    dump(root/'report.json',dict(planned=12,observed=len(seen),technical_stop=stopped,rows=seen,not_observed=[r['dispatch_id'] for r in rows[len(seen):]]))
    print(stem,tag,len(seen),stopped,flush=True)
    return not stopped
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--self-test',action='store_true');a.add_argument('--start-approved',action='store_true');args=a.parse_args()
    meta=preflight()
    if args.self_test: print(json.dumps(meta,sort_keys=True));sys.exit(0)
    require(args.start_approved,'explicit one-time preregistered run required')
    OUT.mkdir();dump(OUT/'preflight.json',meta)
    for stem in STEMS:
        for tag in MODELS:
            if not run(stem,tag):sys.exit(2)
