"""A019 local-only CPU generation, matched A018 settings and explicit resource guard."""
import argparse,json,os,secrets,socket,subprocess,sys,threading,time
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from run_matched_windows import ROOT,SERVER,MODELS,OPENER,BASE,digest,dump,think_view,flags_for
from b_quantization_dev65_cuda_probe import available,gpu
from b_runner_dev01 import strict_json
FIXTURE=ROOT/'e-psi/evidence/v36_a019_loc_bilingual_plan.json'
FIXTURE_SHA='f8fdca66258c10a0576daa2819eb6a566c8c861bc1be4f514be539006c51e776'
SOURCE=ROOT/'e-psi/evidence/v36_a019_loc_bilingual_source_draft.json'
SOURCE_SHA='013bbdf46522151d58a326a195e3b50cd2a9e8686b1be94da42573adf2d1476b'
PRIOR=ROOT/'e-psi/evidence/v36_a019_loc_bilingual_prior_screen.json'
PRIOR_SHA='70d390991e82c05a66196ed5e5f4ca86552e17d7d1541f32d11f62a91caa2f70'
HELPER_SHA='9bdac763734d7e218f57823bdae88844be2aa1aa59ff23eea671cf4adf387817'
BIN_SHA='8f3d4c007ce18d85ceb1258030510c4270a4a6d4cc6273a29ac348d4a580f9a9'
RUNTIME='version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64'
KIND='a019loc'
PRELOAD={'1.7b':5*2**30,'8b':int(8.5*2**30)}
CUTOFF=int(2.5*2**30)
def require(ok,msg):
    if not ok:raise ValueError(msg)
def preflight(tag,n,g):
    return n>=PRELOAD[tag] and g['free_mib']>=5400 and g['utilization_percent']<=5 and g['temperature_c']<=70
def safe(n,g):
    return n>=CUTOFF and g['free_mib']>=1536 and g['temperature_c']<80
def make_plan(tag):
    require(digest(FIXTURE)==FIXTURE_SHA and digest(SOURCE)==SOURCE_SHA and digest(PRIOR)==PRIOR_SHA,'artifact identity')
    p=strict_json(FIXTURE.read_bytes());s=strict_json(PRIOR.read_bytes())
    require(s['source_draft_sha256']==SOURCE_SHA and s['combined']==dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False),'prior screen')
    rows=[dict(label=r['label'],dispatch_id=r['dispatch_id'],payload=r['payload']) for r in p if r['model']==tag]
    require(len(rows)==len({r['dispatch_id'] for r in rows})==6,'roster')
    for r in rows:
        a=r['payload']
        require(set(a)=={'model','messages','temperature','seed','max_tokens','stream','cache_prompt'} and a['model']==MODELS[tag][1] and a['temperature']==0 and a['seed']==42 and a['max_tokens']==384 and a['cache_prompt'] is False and a['stream'] is False,'payload identity')
    return rows
def command(tag):
    filename,alias,expected=MODELS[tag];model=ROOT/filename
    return [str(SERVER),'-m',str(model),'--alias',alias,'--offline','--host','127.0.0.1','--port','17861','--no-ui','--no-warmup','-ngl','0','-c','2048','-np','1','-t','4','-tb','4','-b','2048','-ub','512','--seed','42','--reasoning','off','--reasoning-format','none','--no-cache-prompt','--cache-ram','0']
def self_test():
    for tag in MODELS:make_plan(tag)
    g=dict(free_mib=5955,utilization_percent=0,temperature_c=56)
    assert preflight('8b',PRELOAD['8b'],g) and not preflight('8b',PRELOAD['8b']-1,g)
    assert safe(CUTOFF,g) and not safe(CUTOFF-1,g) and not safe(CUTOFF,dict(g,temperature_c=80))
    print('A019 frozen plan, guard boundaries; no model or key opened')
def run(tag):
    from run_b_minimum_gate_14b_dev75_windows import preflight as b75_preflight
    require(not any(ROOT.glob(f'probe-{KIND}-{tag}-*')),'already dispatched')
    n=available();g=gpu()
    require(not b75_preflight(n,g),'Dev75 safe preload available; run Dev75 first')
    require(preflight(tag,n,g),'source probe resource preflight')
    require(digest(SERVER)==BIN_SHA and digest(ROOT/'run_matched_windows.py')==HELPER_SHA,'runtime/helper identity')
    filename,alias,want=MODELS[tag]; require(digest(ROOT/filename)==want,'model identity')
    rows=make_plan(tag)
    with socket.socket() as sock:sock.bind(('127.0.0.1',17861))
    version=subprocess.run([str(SERVER),'--version'],cwd=SERVER.parent,capture_output=True,text=True,check=True,timeout=30)
    require((version.stdout+version.stderr).strip()==RUNTIME,'runtime version')
    n=available();g=gpu();require(preflight(tag,n,g) and not b75_preflight(n,g),'resource drift or Dev75 now available')
    root=ROOT/f'probe-{KIND}-{tag}-{secrets.token_hex(16)}';root.mkdir()
    args=command(tag);key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))};env['LLAMA_API_KEY']=key
    dump(root/'plan.json',rows)
    dump(root/'metadata.json',dict(kind=KIND,model=tag,model_sha256=want,fixture_sha256=FIXTURE_SHA,runtime=RUNTIME,binary_sha256=BIN_SHA,helper_sha256=HELPER_SHA,command=args,runner_sha256=digest(Path(__file__)),prior_screen_sha256=PRIOR_SHA,source_sha256=SOURCE_SHA,host_preload_bytes=n,gpu_preload=g,host_preload_min=PRELOAD[tag],host_cutoff=CUTOFF,scope='method-development/evaluation only; no model training',human_ground_truth=False,acceptance_claimed=False,planned=6))
    def request(endpoint,payload=None,timeout=5):
        h={'Authorization':'Bearer '+key}
        if payload is not None:h['Content-Type']='application/json'
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode('utf-8'),headers=h)
        with OPENER.open(req,timeout=timeout) as res:return res.read()
    output=[];stopped=False;error=None;guard=threading.Event();end=threading.Event();samples=[]
    with (root/'server.log').open('xb') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not end.wait(1):
                if proc.poll() is not None:break
                try:
                    h=available();g=gpu();samples.append((h,g['free_mib'],g['temperature_c']));ok=safe(h,g)
                except Exception:ok=False
                if not ok:guard.set();proc.terminate();break
        watcher=threading.Thread(target=watch,daemon=True);watcher.start()
        try:
            cutoff=time.monotonic()+180
            while time.monotonic()<cutoff:
                if proc.poll() is not None:raise RuntimeError('server exited')
                try:
                    if json.loads(request('/health',timeout=2)).get('status')=='ok':break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('health timeout')
            models=json.loads(request('/v1/models'));require(any(m.get('id')==alias for m in models['data']),'alias');dump(root/'models.json',models)
            try:
                props=json.loads(request('/props'));props.pop('model_path',None);dump(root/'server_props.json',props)
            except (OSError,ValueError) as ex:dump(root/'server_props_unavailable.json',{'error':str(ex)})
            for row in rows:
                if guard.is_set():stopped=True;break
                ident=row['dispatch_id'];t=time.monotonic();rec=dict(label=row['label'],dispatch_id=ident,status='error',raw_text=None);details={}
                try:
                    body=request('/v1/chat/completions',row['payload'],180);(root/(ident+'-http.json')).write_bytes(body)
                    res=json.loads(body);c=res['choices'][0];msg=c['message'];raw=msg.get('content');details.update(finish_reason=c.get('finish_reason'),usage=res.get('usage'),timings=res.get('timings'))
                    if type(raw) is str:rec['raw_text']=raw;details['view']=think_view(raw,msg.get('reasoning_content'))
                    if c.get('finish_reason')=='length':rec['status']='truncated'
                    elif c.get('finish_reason')=='stop' and type(raw) is str and raw.strip():rec['status']='ok'
                except HTTPError as ex:details['http_status']=ex.code;(root/(ident+'-http-error.bin')).write_bytes(ex.read())
                except TimeoutError as ex:rec['status']='timeout';details['error']=str(ex)
                except Exception as ex:details['error']=repr(ex)
                details['seconds']=time.monotonic()-t;details['technical_flags']=flags_for(rec,details);output.append(dict(**rec,details=details));dump(root/(ident+'-result.json'),output[-1])
                if details['technical_flags']:stopped=True;break
        except Exception as ex:stopped=True;error=type(ex).__name__+': '+str(ex)
        finally:
            end.set();watcher.join(timeout=15)
            if proc.poll() is None:proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    sent={r['dispatch_id'] for r in output}
    result=dict(planned=6,observed=len(output),technical_stop=stopped or guard.is_set(),rows=output,not_observed=[r['label'] for r in rows if r['dispatch_id'] not in sent],acceptance_claimed=False,resource_guard=guard.is_set(),error=error,min_host_bytes=min((x[0] for x in samples),default=None),min_gpu_mib=min((x[1] for x in samples),default=None),max_gpu_temperature_c=max((x[2] for x in samples),default=None))
    dump(root/'report.json',result)
    print(json.dumps(dict(output=str(root),observed=len(output),planned=6,technical_stop=result['technical_stop'])),flush=True)
    return not result['technical_stop'] and len(output)==6
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--self-test',action='store_true');a.add_argument('--start-approved',action='store_true');a.add_argument('--model',choices=MODELS,default='1.7b');a=a.parse_args()
    if a.self_test:self_test()
    elif a.start_approved:raise SystemExit(0 if run(a.model) else 2)
    else:raise SystemExit('Explicit --start-approved required')
