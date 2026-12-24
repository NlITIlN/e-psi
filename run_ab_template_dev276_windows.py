"""Dev276: single-factor isolated local-only 4B template control; no oracle or author keys loaded."""
import argparse,csv,ctypes,hashlib,json,os,secrets,shutil,socket,subprocess,threading,time
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
import ab_template_dev276_plan as p
ROOT=Path(__file__).resolve().parent.parent
PIN="fd06c708ea07a9459c59d9ac44d09d6f0ef9b57985793c62ee6020c9be99bf29"
BASE_URL="http://127.0.0.1:17863"
GPU_NAME="NVIDIA GeForce RTX 2060 with Max-Q Design"
RUNTIME_MANIFEST=Path(__file__).resolve().parent/"evidence/v36_b_quantization_dev65_cuda_probe_manifest.json"
RUNTIME_MANIFEST_SHA="78b79e7892b9960d9ad4ee80514dbaa79ce1ed224bdbfb9b562ab09bd6198685"
CREATE_NO_WINDOW=getattr(subprocess,"CREATE_NO_WINDOW",0)
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
OPENER=build_opener(ProxyHandler({}),NoRedirect())
def req(ok,msg):
    if not ok:raise RuntimeError(msg)
def dump(path,d):
    path.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode())
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
class MemoryStatus(ctypes.Structure):
    _fields_=[("dwLength",ctypes.c_ulong),("dwMemoryLoad",ctypes.c_ulong),("ullTotalPhys",ctypes.c_ulonglong),("ullAvailPhys",ctypes.c_ulonglong),("ullTotalPageFile",ctypes.c_ulonglong),("ullAvailPageFile",ctypes.c_ulonglong),("ullTotalVirtual",ctypes.c_ulonglong),("ullAvailVirtual",ctypes.c_ulonglong),("ullAvailExtendedVirtual",ctypes.c_ulonglong)]
def available():
    m=MemoryStatus();m.dwLength=ctypes.sizeof(MemoryStatus)
    req(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))!=0,"memory status")
    return m.ullAvailPhys
def gpu():
    r=subprocess.run(["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu,temperature.gpu","--format=csv,noheader,nounits"],check=True,capture_output=True,text=True,timeout=8,creationflags=CREATE_NO_WINDOW)
    lines=list(csv.reader(r.stdout.strip().splitlines()));req(len(lines)==1 and len(lines[0])==6,"one GPU required")
    name,drv,total,free,util,temp=[x.strip() for x in lines[0]]
    req(name==GPU_NAME and int(total)==6144,"GPU identity")
    return dict(name=name,driver=drv,total_mib=int(total),free_mib=int(free),utilization_percent=int(util),temperature_c=float(temp))
def resource():
    return dict(host_bytes=available(),disk_bytes=shutil.disk_usage(ROOT).free,gpu=gpu())
def safe(x,g):
    return x["host_bytes"]>=g["host_floor_bytes"] and x["disk_bytes"]>=g["disk_floor_bytes"] and x["gpu"]["free_mib"]>=g["gpu_floor_mib"] and x["gpu"]["temperature_c"]<g["gpu_temp_c_cutoff"]
def preload(x,g):
    return safe(x,g) and x["host_bytes"]>=g["host_preload_bytes"] and x["gpu"]["free_mib"]>=g["gpu_preload_mib"] and x["gpu"]["temperature_c"]<=g["gpu_preload_temp_c_max"] and x["gpu"]["utilization_percent"]<=g["gpu_preload_util_percent_max"]
def process_list_has_server(raw):
    req(type(raw) is bytes and bool(raw.strip()),"process inventory unavailable")
    return any(line.lstrip().lower().startswith(b'"llama-server.exe",') for line in raw.splitlines())
def existing_server():
    # Windows localized tasklist may use OEM encoding even when Python uses UTF-8.
    # Check ASCII executable field directly; do not decode unrelated process details.
    r=subprocess.run(["tasklist","/FI","IMAGENAME eq llama-server.exe","/FO","CSV","/NH"],capture_output=True,timeout=8,creationflags=CREATE_NO_WINDOW,check=True)
    return process_list_has_server(r.stdout)
def request(key,endpoint,payload=None,timeout=5):
    h={"Authorization":"Bearer "+key}
    if payload is not None:h["Content-Type"]="application/json"
    req(endpoint.startswith("/") and not endpoint.startswith("//"),"endpoint")
    q=Request(BASE_URL+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True,allow_nan=False).encode(),headers=h)
    with OPENER.open(q,timeout=timeout) as r:
        raw=r.read(2*1024*1024+1);req(len(raw)<=2*1024*1024,"oversized response");return raw
def props_check(d,plan):
    req(d.get("model_alias")==plan["model"]["alias"],"props model alias")
    req(d.get("total_slots")==1 and d["default_generation_settings"]["n_ctx"]==2048,"context/slots")
    req(hashlib.sha256(d["chat_template"].encode()).hexdigest()==plan["runtime"]["template_sha256"],"template mismatch")
    params=d["default_generation_settings"]["params"]
    req(params["seed"]==42 and params["reasoning_format"]=="none","seed/reasoning")
    for k,v in {"temperature":0,"top_k":40,"top_p":.95,"min_p":.05,"repeat_penalty":1.0,"presence_penalty":0,"frequency_penalty":0}.items():req(abs(params[k]-v)<1e-6,"sampler "+k)
def classify_http(raw):
    res=json.loads(raw);c=res["choices"][0];m=c["message"];text=m.get("content")
    raw_text=text if type(text) is str else None
    status="truncated" if c.get("finish_reason")=="length" else "ok" if c.get("finish_reason")=="stop" and raw_text and raw_text.strip() else "empty_or_other"
    return dict(status=status,finish_reason=c.get("finish_reason"),raw_text=raw_text,reasoning_present=bool(m.get("reasoning_content")),usage=res.get("usage"),timings=res.get("timings"))
def preflight(plan):
    m=ROOT/plan["model"]["file"];s=ROOT/plan["runtime"]["relative_executable"]
    req(m.is_file() and m.stat().st_size==plan["model"]["bytes"] and sha(m)==plan["model"]["sha256"],"model digest")
    req(s.is_file() and sha(s)==plan["runtime"]["sha256"],"runtime digest")
    req(sha(RUNTIME_MANIFEST)==RUNTIME_MANIFEST_SHA,"runtime dependency manifest")
    expected=json.loads(RUNTIME_MANIFEST.read_bytes())["runtime_files"]
    actual={f.name:sha(f) for f in sorted(s.parent.iterdir()) if f.is_file() and f.suffix.lower() in (".exe",".dll")}
    req(actual==expected and len(actual)==55,"runtime dependency drift")
    req(not existing_server(),"existing llama-server, not touching")
    with socket.socket() as sock:sock.bind(("127.0.0.1",17863))
    r=resource();req(preload(r,plan["guard"]),"resource preflight")
    v=subprocess.run([str(s),"--version"],capture_output=True,text=True,check=True,timeout=30,creationflags=CREATE_NO_WINDOW)
    req((v.stdout+v.stderr).strip()==plan["runtime"]["version"],"runtime identity")
    dev=subprocess.run([str(s),"--list-devices"],cwd=s.parent,capture_output=True,text=True,timeout=30,creationflags=CREATE_NO_WINDOW)
    req(dev.returncode==0 and "CUDA0: "+GPU_NAME in dev.stdout+dev.stderr,"CUDA device discovery")
    x=resource();req(preload(x,plan["guard"]),"resource drift during discovery")
    return m,s,x,dict(returncode=dev.returncode,stdout=dev.stdout,stderr=dev.stderr)
def run():
    plan=p.load(PIN);out=ROOT/plan["run_directory"];req(not out.exists(),"prior run directory exists; no retry")
    model,server,pre,device=preflight(plan)
    out.mkdir(exist_ok=False)
    args=[str(server),"-m",str(model)]+plan["args"]
    key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(("LLAMA_ARG_","HF_TOKEN","LLAMA_API_KEY"))}
    env["LLAMA_API_KEY"]=key
    dump(out/"metadata.json",dict(plan_sha256=PIN,runner_sha256=sha(Path(__file__)),preflight=pre,device=device,runtime_dependency_manifest_sha256=RUNTIME_MANIFEST_SHA,runtime_dependency_count=55,command=args,scope=plan["scope"],planned_by_mode=plan["planned_by_mode"]))
    rows=[];dispatched=[];samples=[];guard=threading.Event();stop=threading.Event();reason=None;error=None;proc=None;watcher=None;start=time.monotonic();callstart=None
    def watch():
        while not stop.wait(plan["guard"]["resource_poll_seconds"]):
            if proc.poll() is not None:break
            try:x=resource();samples.append(x);ok=safe(x,plan["guard"])
            except Exception:ok=False
            if not ok:
                guard.set()
                if proc.poll() is None:proc.terminate()
                break
    try:
        with (out/"server.log").open("xb") as log:
            proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=server.parent,env=env,creationflags=CREATE_NO_WINDOW)
            watcher=threading.Thread(target=watch,daemon=True);watcher.start()
            ready=time.monotonic()+plan["guard"]["health_timeout_seconds"]
            while time.monotonic()<ready:
                req(proc.poll() is None and not guard.is_set(),"server exited before health")
                try:
                    if json.loads(request(key,"/health",timeout=2)).get("status")=="ok":break
                except (OSError,ValueError,RuntimeError):time.sleep(1)
            else:raise TimeoutError("health cutoff")
            models=json.loads(request(key,"/v1/models"));req(any(x.get("id")==plan["model"]["alias"] for x in models["data"]),"endpoint model alias")
            props=json.loads(request(key,"/props"));props_check(props,plan)
            dump(out/"props_projection.json",dict(model_alias=props["model_alias"],total_slots=props["total_slots"],context=props["default_generation_settings"]["n_ctx"],template_sha256=hashlib.sha256(props["chat_template"].encode()).hexdigest(),samplers={k:props["default_generation_settings"]["params"][k] for k in ("seed","temperature","top_k","top_p","min_p","repeat_penalty","reasoning_format","presence_penalty","frequency_penalty")}))
            callstart=time.monotonic()
            for row in plan["rows"]:
                if guard.is_set() or not safe(resource(),plan["guard"]):reason="resource_guard";break
                remaining=plan["guard"]["total_inference_seconds"]-(time.monotonic()-callstart)
                if remaining<=0:reason="total_inference_cutoff";break
                i=row["dispatch_id"];dispatch=dict(id=row["id"],mode=row["mode"],dispatch_id=i,prompt_sha256=row["prompt_sha256"])
                dump(out/(i+"-dispatch.json"),dispatch);dispatched.append(i)
                t=time.monotonic();rec={**dispatch,"status":"transport_error","raw_text":None}
                try:
                    raw=request(key,"/v1/chat/completions",row["payload"],timeout=min(remaining,plan["guard"]["request_timeout_seconds"]))
                    (out/(i+"-http.json")).open("xb").write(raw)
                    rec.update(classify_http(raw))
                except HTTPError as ex:
                    rec["http_status"]=ex.code;reason="http_error_no_retry"
                except (TimeoutError,URLError,OSError) as ex:
                    rec["error_type"]=type(ex).__name__;reason="transport_error_no_retry"
                except Exception as ex:
                    rec["error_type"]=type(ex).__name__;reason="response_error_no_retry"
                rec["seconds"]=round(time.monotonic()-t,3);rows.append(rec);dump(out/(i+"-result.json"),rec)
                if reason:break
                # A valid HTTP response can have malformed model content or a length cutoff.
                # Preserve raw and continue; no rerender, no extraction, no semantic verdict here.
            if reason is None:reason="completed" if len(rows)==len(plan["rows"]) else "stopped"
    except Exception as e:
        error=type(e).__name__+": "+str(e)[:200]
        reason="resource_guard" if guard.is_set() else "preflight_or_runtime_error"
    finally:
        stop.set()
        if watcher:watcher.join(timeout=15)
        if proc and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=15)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=15)
        if guard.is_set():reason="resource_guard"
        unobserved=[r["dispatch_id"] for r in plan["rows"] if r["dispatch_id"] not in dispatched]
        counts={}
        for mode,n in plan["planned_by_mode"].items():
            rr=[r for r in rows if r["mode"]==mode];counts[mode]=dict(planned=n,dispatched=len(rr),http_model_text=sum(type(r.get("raw_text")) is str and bool(r["raw_text"].strip()) for r in rr),status_ok=sum(r["status"]=="ok" for r in rr),truncated=sum(r["status"]=="truncated" for r in rr))
        report=dict(schema="v37_dev276_template_kwargs_local_observation",plan_sha256=PIN,runner_sha256=sha(Path(__file__)),model_sha256=plan["model"]["sha256"],runtime_sha256=plan["runtime"]["sha256"],stop_reason=reason,error=error,seconds=round(time.monotonic()-start,3),dispatched=dispatched,unobserved=unobserved,rows=rows,counts=counts,resource_samples=len(samples),min_host_bytes=min([x["host_bytes"] for x in samples]+[pre["host_bytes"]]),min_gpu_free_mib=min([x["gpu"]["free_mib"] for x in samples]+[pre["gpu"]["free_mib"]]),max_gpu_temperature_c=max([x["gpu"]["temperature_c"] for x in samples]+[pre["gpu"]["temperature_c"]]),server_exited=(proc is None or proc.poll() is not None),scientific_actual_n=0,human_gold=False,scientific_admission=False,model_training=False,external_source_dispatch=False)
        dump(out/"report.json",report)
        print(json.dumps({k:report[k] for k in ("stop_reason","error","seconds","counts","resource_samples","min_host_bytes","min_gpu_free_mib","max_gpu_temperature_c","server_exited")},ensure_ascii=False))
    return reason=="completed"
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--run",action="store_true");args=a.parse_args()
    if args.run:raise SystemExit(0 if run() else 2)
    print("Plan replay",len(p.load(PIN)["rows"]),"no inference")
