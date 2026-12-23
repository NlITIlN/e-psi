"""Dev65: same Dev64 non-mmap arm; file-backed device discovery instead of intermittent pipe capture."""
import argparse,os,secrets,socket,subprocess,threading,time,tempfile
from pathlib import Path
from urllib.request import Request
from b_runner_dev01 import canonical,sha,strict_json
from b_quantization_dev59_probe import build as b59,validate_manifest,props_projection,validate_actual_props,embedded_template,load_rows,normalized,require,TEMPLATE,TEMPLATE_SHA,MODELS
from b_quantization_dev59_probe_receipt import PIN as B59_PIN
from run_b_quantization_dev58_windows import available
from run_b_reproduction_dev50_windows import ROOT,REPO,OPENER,BASE,digest,dump
PATH=REPO/'evidence/v36_b_quantization_dev65_cuda_probe_manifest.json'
PREV=REPO/'evidence/v36_b_quantization_dev64_cuda_probe_manifest.json'
PREV_SHA='a68b2c37a6abb8b4838ae8476a8cd1e130127c1d87452b0e957cca07802eff7e'
BLOCK=REPO/'evidence/v36_b64_cuda_static_block.json'
BLOCK_SHA='55e13b64be4bbd97e1d24d7a7f6b7df2ad0497a08c2929569738fec8831d69ab'
BIN=ROOT/'b60-cuda-runtime/bin';SERVER=BIN/'llama-server.exe'
RUNTIME='version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64'
BIN_SHA='8f3d4c007ce18d85ceb1258030510c4270a4a6d4cc6273a29ac348d4a580f9a9'
ARCHIVES={'llama-b13171-bin-win-cuda-12.4-x64.zip':'eeb76673d161f9711eccc069628d922ed2e21447f9204908a8b51c48bf07207b','cudart-llama-bin-win-cuda-12.4-x64.zip':'8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6'}
GPU='NVIDIA GeForce RTX 2060 with Max-Q Design'
DRIVER='621.47'
LAYERS=12
HOST_PRELOAD=8.5*2**30
HOST_CUTOFF=1.5*2**30
GPU_PRELOAD=5400
GPU_CUTOFF=1536
TEMP_PRELOAD=70
TEMP_CUTOFF=83
def gpu():
    v=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],check=True,capture_output=True,text=True,timeout=10)
    rows=[s.strip().split(',') for s in v.stdout.strip().splitlines()]
    require(len(rows)==1 and len(rows[0])==6,'one GPU required')
    name,driver,total,free,util,temp=[x.strip() for x in rows[0]]
    require(name==GPU and driver==DRIVER and int(total)==6144,'GPU identity')
    return dict(name=name,driver=driver,total_mib=int(total),free_mib=int(free),utilization_percent=int(util),temperature_c=float(temp))
def gate(host,g):
    return host>=HOST_PRELOAD and g['free_mib']>=GPU_PRELOAD and g['utilization_percent']<=5 and g['temperature_c']<=TEMP_PRELOAD
def safe(host,g):
    return host>=HOST_CUTOFF and g['free_mib']>=GPU_CUTOFF and g['temperature_c']<TEMP_CUTOFF
def command(tag):
    from b_quantization_dev59_probe import command as old
    a=old(tag);a[0]=str(SERVER);a[a.index('-ngl')+1]=str(LAYERS)
    return a+['--device','CUDA0','--split-mode','none','--main-gpu','0','--fit','off','--load-mode','none']
def runtime_files():
    return {p.name:digest(p) for p in sorted(BIN.iterdir()) if p.is_file() and p.suffix.lower() in ('.exe','.dll')}
def build():
    d=validate_manifest(B59_PIN);require(digest(SERVER)==BIN_SHA,'CUDA executable')
    require(sha(PREV.read_bytes())==PREV_SHA and sha(BLOCK.read_bytes())==BLOCK_SHA,'previous plan and static block pins')
    a=normalized(command('q4'));b=normalized(command('q8'));require(sum(x!=y for x,y in zip(a,b))==1,'one factor')
    return dict(schema='v36_b65_cuda_preflight_v1',prior_manifest_sha256=B59_PIN,previous_cuda_manifest_sha256=PREV_SHA,previous_static_capture_sha256=BLOCK_SHA,device_discovery_capture="combined_file",device_discovery_max_attempts=2,device_discovery_empty_delay_seconds=3,source_release='https://github.com/ggml-org/llama.cpp/releases/tag/b13171',
        published_attestation='https://github.com/ggml-org/llama.cpp/attestations/79689881',archives=ARCHIVES,runtime=RUNTIME,binary_sha256=BIN_SHA,
        runtime_files=runtime_files(),model_hashes=d['model_hashes'],commands={'q4':a,'q8':b},expected_props=d['expected_props'],roster_sha256=d['roster_sha256'],
        gpu_name=GPU,driver=DRIVER,layers=LAYERS,host_preload_bytes=int(HOST_PRELOAD),host_cutoff_bytes=int(HOST_CUTOFF),gpu_preload_mib=GPU_PRELOAD,gpu_cutoff_mib=GPU_CUTOFF,temperature_preload_c=TEMP_PRELOAD,temperature_cutoff_c=TEMP_CUTOFF,load_mode="none",
        scope='new explicit load-mode none CUDA condition, non-generative auxiliary probe only; not CPU replay or numerical verdict',scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(pin):
    require(sha(PATH.read_bytes())==pin,'manifest SHA')
    d=strict_json(PATH.read_bytes());require(d==build(),'manifest replay')
    return d
def discover_once():
    with tempfile.TemporaryFile() as f:
        p=subprocess.run([str(SERVER),'--list-devices'],cwd=BIN,stdout=f,stderr=subprocess.STDOUT,timeout=30)
        f.seek(0);out=f.read().decode('utf-8','replace')
    return dict(returncode=p.returncode,stdout=out,stderr='')
def discover(tag,pin,read=discover_once,sleep=time.sleep):
    attempts=[]
    for i in range(2):
        x=read();attempts.append(x)
        ok=x['returncode']==0 and 'CUDA0: '+GPU in x['stdout']+x['stderr']
        if ok or x['returncode']!=0 or (x['stdout']+x['stderr']).strip():break
        if i==0:sleep(3)
    d=dict(schema='v36_b65_device_discovery_v1',tag=tag,manifest_sha256=pin,attempts=attempts,verified=ok,inference_dispatched=False)
    return d

def static(tag,pin):
    d=validate(pin);name,h,_=MODELS[tag];require(digest(ROOT/name)==h,'weight SHA')
    for a,h in ARCHIVES.items():require(digest(BIN.parent/a)==h,'archive SHA')
    v=subprocess.run([str(SERVER),'--version'],check=True,capture_output=True,text=True)
    require((v.stdout+v.stderr).strip()==RUNTIME,'version')
    disc=discover(tag,pin);f=ROOT/('b65_cuda_discovery_'+tag+'_'+str(time.time_ns())+'.json');raw=canonical(disc);f.open('xb').write(raw);print('device discovery',f.name,sha(raw),disc['verified'],flush=True)
    require(disc['verified'],'CUDA device detected; diagnostic saved')
    require(TEMPLATE.read_bytes()==embedded_template(ROOT/MODELS['q4'][0]) and digest(TEMPLATE)==TEMPLATE_SHA,'template pin')
    return d,dict(file=f.name,sha256=sha(raw),receipt=disc)
def probe(tag,pin):
    d,discovery=static(tag,pin);resource=gpu();host=available()
    require(gate(host,resource),'resource guard, no launch')
    out=ROOT/('b65_cuda_probe_'+tag+'_v1');require(not out.exists(),'already attempted')
    with socket.socket() as sock:sock.bind(('127.0.0.1',17861))
    out.mkdir();key=secrets.token_urlsafe(32);env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))};env['LLAMA_API_KEY']=key
    dump(out/'metadata.json',dict(manifest_sha256=pin,tag=tag,model_sha256=MODELS[tag][1],command=d['commands'][tag],host_preload_bytes=host,gpu_preload=resource,device_discovery=discovery,inference_dispatched=False))
    def request(endpoint,payload=None,timeout=10):
        headers={'Authorization':'Bearer '+key}
        if payload is not None:headers['Content-Type']='application/json'
        req=Request(BASE+endpoint,data=None if payload is None else canonical(payload),headers=headers)
        with OPENER.open(req,timeout=timeout) as res:return strict_json(res.read())
    stop=threading.Event();low=threading.Event();mins=[];seen=[];err=None
    with (out/'server.log').open('xb') as log:
        proc=subprocess.Popen(command(tag),stdout=log,stderr=subprocess.STDOUT,cwd=BIN,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not stop.wait(1):
                if proc.poll() is not None:break
                try:n=available();g=gpu();mins.append((n,g['free_mib'],g['temperature_c']));ok=safe(n,g)
                except Exception:ok=False
                if not ok:low.set();proc.terminate();break
        w=threading.Thread(target=watch,daemon=True);w.start()
        try:
            until=time.monotonic()+180
            while time.monotonic()<until:
                require(proc.poll() is None and not low.is_set(),'server stopped or resource guard')
                try:
                    if request('/health',timeout=2).get('status')=='ok':break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('health timeout')
            props=request('/props');dump(out/'effective_props.json',props_projection(props));validate_actual_props(props,d)
            for row in load_rows()[2]:
                ask={'messages':row['payload']['messages'],'add_generation_prompt':True}
                prompt=request('/apply-template',ask).get('prompt');require(type(prompt) is str and prompt,'render absent')
                ts=request('/tokenize',{'content':prompt,'add_special':True,'parse_special':True}).get('tokens')
                require(type(ts) is list and ts and all(type(t) is int for t in ts),'token IDs unavailable')
                rec=dict(dispatch_id=row['dispatch_id'],render_sha256=sha(prompt.encode()),tokens_sha256=sha(canonical(ts)),token_count=len(ts))
                seen.append(rec);dump(out/(row['dispatch_id']+'.json'),rec)
        except Exception as ex:err=type(ex).__name__+': '+str(ex)
        finally:
            stop.set();w.join(timeout=15)
            if proc.poll() is None:proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    summary=dict(schema='v36_b65_cuda_probe_v1',manifest_sha256=pin,tag=tag,rows=seen,planned=12,observed=len(seen),error=err,resource_guard=low.is_set(),
        min_host_bytes=min((x[0] for x in mins),default=None),min_gpu_mib=min((x[1] for x in mins),default=None),max_gpu_temperature_c=max((x[2] for x in mins),default=None),inference_dispatched=False)
    dump(out/'report.json',summary);print(canonical(summary).decode());return err is None and len(seen)==12
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--write-plan',action='store_true');a.add_argument('--pin');a.add_argument('--probe',choices=MODELS);x=a.parse_args()
    if x.write_plan:
        d=build();raw=canonical(d);PATH.open('xb').write(raw);print(sha(raw))
    elif x.probe and x.pin:raise SystemExit(0 if probe(x.probe,x.pin) else 2)
    else:raise SystemExit('explicit action required')