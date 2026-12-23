"""B75 append-only 14B extension, same settings and gate, no training or scientific admission."""
import argparse, hashlib, json, os, secrets, socket, subprocess, time, re, threading
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from urllib.request import Request
from urllib.error import HTTPError

from run_matched_windows import ROOT, OPENER, BASE, digest, dump, think_view, flags_for
from b_quantization_dev65_cuda_probe import available,gpu,SERVER,BIN_SHA,RUNTIME,discover_once


MODELS={'14b':('Qwen3-14B-Q4_K_M.gguf','qwen3-14b-q4km','5ff1fe7a07aebc8d090682d01b17cf268a1b4680c6477050ce75a600aecb9efb')}
ORDER=('14b',)
HOST_PRELOAD=9*2**30
HOST_CUTOFF=2*2**30
GPU_PRELOAD=5400
GPU_CUTOFF=1536
TEMP_PRELOAD=70
TEMP_CUTOFF=80

def preflight(h,g):return h>=HOST_PRELOAD and g['free_mib']>=GPU_PRELOAD and g['utilization_percent']<=5 and g['temperature_c']<=TEMP_PRELOAD

def safe(h,g):return h>=HOST_CUTOFF and g['free_mib']>=GPU_CUTOFF and g['temperature_c']<TEMP_CUTOFF

FIXTURE=ROOT/"e-psi"/"evidence"/"v36_b_minimum_gate_14b_dev75_plan.json"
FIXTURE_SHA="4b5486f49085dce6de59af2f4fd34c30a8a3717a228e93ba62f19f07b6fe15f4"
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'

def canonical_body(text,kind):
    return kind=="b75gate" and isinstance(text,str) and re.fullmatch(r"(?:Probability: (?:0\.[0-9][05]|1\.00)|Insufficient information)",text.strip()) is not None

def make_plan(kind,alias):
    if kind!="b75gate":raise ValueError("unknown probe")
    if digest(FIXTURE)!=FIXTURE_SHA:raise ValueError("frozen plan raw digest mismatch")
    from t15_t16_reference import unique_pairs,no_nonfinite
    p=json.loads(FIXTURE.read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
    raw=json.dumps(p,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
    if hashlib.sha256(raw).hexdigest()!=FIXTURE_SHA:raise ValueError("plan canonical mismatch")
    rows=[dict(label=r["root"]+":"+r["domain"]+":"+r["item"],dispatch_id=r["dispatch_id"],payload=r["payload"]) for r in p if r["payload"]["model"]==alias]
    if len(rows)!=24 or len({r["dispatch_id"] for r in rows})!=24:raise ValueError("bad roster")
    return rows

def self_test():
    for tag in MODELS:
        p=make_plan("b75gate",MODELS[tag][1])
        assert len(p)==24 and len({r["dispatch_id"] for r in p})==24
        assert all(r["payload"]["cache_prompt"] is False and r["payload"]["max_tokens"]==128 and r["payload"]["seed"]==42 and r["payload"]["temperature"]==0 for r in p)
        assert all(set(r["payload"])=={"model","messages","temperature","seed","max_tokens","stream","cache_prompt"} for r in p)
    assert canonical_body("Insufficient information","b75gate")
    assert canonical_body("Probability: 0.65","b75gate")
    assert not canonical_body("Probability: 0.67","b75gate")
    print("B75 frozen plan 24 prompts per model; oracle not opened; no inference")

def run(kind,tag):
    grammar=GRAMMAR
    if kind!="b75gate": raise ValueError("B75 only")
    if any(ROOT.glob(f"probe-{kind}-{tag}-*")):raise ValueError("prior factor dispatch exists; do not retry")
    filename,alias,expected=MODELS[tag]; model=ROOT/filename
    if model.stat().st_size!=9001753376 or digest(model)!=expected: raise ValueError("model size or digest mismatch")
    preload = available()
    gpre=gpu()
    if not preflight(preload,gpre):raise RuntimeError('host/GPU preflight')
    if digest(SERVER)!=BIN_SHA:raise RuntimeError('runtime hash')
    with socket.socket() as sock: sock.bind(("127.0.0.1",17861))
    rows=make_plan(kind,alias)
    version=subprocess.run([str(SERVER),"--version"],capture_output=True,text=True,check=True)
    if (version.stdout+version.stderr).strip()!=RUNTIME:raise RuntimeError("runtime version drift")
    disc=discover_once()
    if disc['returncode']!=0 or 'CUDA0: NVIDIA GeForce RTX 2060 with Max-Q Design' not in disc['stdout']+disc['stderr']:raise RuntimeError('CUDA discovery not verified; no inference')
    if not preflight(available(),gpu()):raise RuntimeError('resource drift during discovery; no inference')
    nonce=secrets.token_hex(16); root=ROOT/(f"probe-{kind}-{tag}-{nonce}"); root.mkdir()
    args=[str(SERVER),"-m",str(model),"--alias",alias,"--offline","--host","127.0.0.1","--port","17861",
          "--no-ui","--no-warmup","-ngl","12","-c","1024","-np","1","-t","4","-tb","4",
          "-b","512","-ub","128","--seed","42","--reasoning","off","--reasoning-format","none",
          "--no-cache-prompt","--cache-ram","0","--grammar",grammar,"--jinja","--device","CUDA0","--split-mode","none","--main-gpu","0","--fit","off","--load-mode","none","--temp","0","--top-k","40","--top-p","0.95","--min-p","0.05","--repeat-penalty","1.0","--presence-penalty","0","--frequency-penalty","0"]
    key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(("LLAMA_ARG_","HF_TOKEN","LLAMA_API_KEY"))}
    env["LLAMA_API_KEY"]=key
    dump(root/"plan.json",rows)
    dump(root/"metadata.json",dict(kind=kind,model=tag,model_sha256=expected,fixture_sha256=FIXTURE_SHA,runner_sha256=digest(Path(__file__)),
        runtime=(version.stdout+version.stderr).strip(),runtime_sha256=BIN_SHA,host_preload_bytes=preload,gpu_preload=gpre,device_discovery=disc,command=args,grammar=grammar,scope="method-development/evaluation partition only; no AI model training",
        human_ground_truth=False,acceptance_claimed=False,planned=len(rows)))
    def request(endpoint,payload=None,timeout=5):
        h={"Authorization":"Bearer "+key}
        if payload is not None: h["Content-Type"]="application/json"
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode("utf-8"),headers=h)
        with OPENER.open(req,timeout=timeout) as res: return res.read()
    output=[]; stopped=False; error=None; guard=threading.Event(); stop_watch=threading.Event(); mem_samples=[]
    with (root/"server.log").open("xb") as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not stop_watch.wait(1):
                if proc.poll() is not None: break
                try: n=available(); g=gpu(); mem_samples.append((n,g["free_mib"],g["temperature_c"])); ok=safe(n,g)
                except Exception: ok=False
                if not ok: guard.set(); proc.terminate(); break
        watcher=threading.Thread(target=watch,daemon=True); watcher.start()
        try:
            cutoff=time.monotonic()+180
            while time.monotonic()<cutoff:
                if proc.poll() is not None: raise RuntimeError(f"server exited {proc.returncode}")
                try:
                    if json.loads(request("/health",timeout=2)).get("status")=="ok": break
                except (OSError,ValueError): time.sleep(1)
            else: raise TimeoutError("health timeout")
            models=json.loads(request("/v1/models"))
            if not any(m.get("id")==alias for m in models["data"]): raise RuntimeError("model alias mismatch")
            dump(root/"models.json",models)
            props=json.loads(request('/props'));props.pop('model_path',None);dump(root/'server_props.json',props)
            gs=props['default_generation_settings'];params=gs['params']
            if props['total_slots']!=1 or gs['n_ctx']!=1024 or params['seed']!=42 or params['reasoning_format']!='none':raise RuntimeError('runtime props drift')
            for k,v in {'temperature':0,'top_k':40,'top_p':.95,'min_p':.05,'repeat_penalty':1.0,'presence_penalty':0,'frequency_penalty':0}.items():
                if abs(params[k]-v)>1e-6:raise RuntimeError('sampler props drift: '+k)
            for row in rows:
                if guard.is_set() or not safe(available(),gpu()): guard.set(); stopped=True; break
                t=time.monotonic(); ident=row["dispatch_id"]; rec=dict(label=row["label"],dispatch_id=ident,status="error",raw_text=None); details={}
                try:
                    body=request("/v1/chat/completions",row["payload"],180)
                    (root/(ident+"-http.json")).write_bytes(body)
                    res=json.loads(body); c=res["choices"][0]; msg=c["message"]; raw=msg.get("content")
                    details.update(finish_reason=c.get("finish_reason"),usage=res.get("usage"),timings=res.get("timings"))
                    if type(raw) is str:
                        rec["raw_text"]=raw; details["view"]=think_view(raw,msg.get("reasoning_content"))
                    if c.get("finish_reason")=="length": rec["status"]="truncated"
                    elif c.get("finish_reason")=="stop" and type(raw) is str and raw.strip(): rec["status"]="ok"
                except HTTPError as ex:
                    details["http_status"]=ex.code; (root/(ident+"-http-error.bin")).write_bytes(ex.read())
                except TimeoutError as ex: rec["status"]="timeout"; details["error"]=str(ex)
                except Exception as ex: details["error"]=repr(ex)
                details["seconds"]=time.monotonic()-t; details["technical_flags"]=flags_for(rec,details)
                if rec["status"]=="ok" and not canonical_body(details.get("view",{}).get("answer_body"),kind):
                    details["technical_flags"].append("grammar_output_contract")
                output.append(dict(**rec,details=details))
                dump(root/(ident+"-result.json"),output[-1])
                if details["technical_flags"]: stopped=True; break
        except Exception as ex:
            stopped=True;error=type(ex).__name__+": "+str(ex)
        finally:
            stop_watch.set(); watcher.join(timeout=15)
            if proc.poll() is None: proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
    sent={r["dispatch_id"] for r in output}
    result=dict(planned=len(rows),observed=len(output),technical_stop=stopped,rows=output,
        not_observed=[r["label"] for r in rows if r["dispatch_id"] not in sent],acceptance_claimed=False,host_preload_bytes=preload,min_host_bytes=min((x[0] for x in mem_samples),default=None),min_gpu_mib=min((x[1] for x in mem_samples),default=None),max_gpu_temperature_c=max((x[2] for x in mem_samples),default=None),resource_guard=guard.is_set(),error=error)
    dump(root/"report.json",result)
    print(json.dumps(dict(output=str(root),observed=len(output),planned=len(rows),technical_stop=stopped),ensure_ascii=True))
    return not stopped and not guard.is_set() and len(output)==len(rows)

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--self-test",action="store_true");a.add_argument("--start-approved",action="store_true")
    a.add_argument("--kind",choices=("b75gate",),default="b75gate");a.add_argument("--model",choices=ORDER,default="14b")
    a=a.parse_args()
    if a.self_test: self_test()
    elif a.start_approved: raise SystemExit(0 if run(a.kind,a.model) else 2)
    else: raise SystemExit("Pass --start-approved only after preregistration")
