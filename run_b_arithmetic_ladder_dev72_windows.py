"""B72 fixed arithmetic ladder diagnostic; no training or quality claim."""
import argparse, hashlib, json, os, secrets, socket, subprocess, time, re, threading
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from urllib.request import Request
from urllib.error import HTTPError

from run_matched_windows import ROOT, SERVER, MODELS, OPENER, BASE, digest, dump, think_view, flags_for
from b_quantization_dev65_cuda_probe import available

FIXTURE=ROOT/"e-psi"/"evidence"/"v36_b_arithmetic_ladder_dev72_plan.json"
FIXTURE_SHA="b5acd9fac483f5e51669a5bdec827f93f79701201b34f54c0d60bad65333ba3f"
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'

def canonical_body(text,kind):
    return kind=="b72arithmetic" and isinstance(text,str) and re.fullmatch(r"(?:Probability: (?:0\.[0-9][05]|1\.00)|Insufficient information)",text.strip()) is not None

def make_plan(kind,alias):
    if kind!="b72arithmetic":raise ValueError("unknown probe")
    if digest(FIXTURE)!=FIXTURE_SHA:raise ValueError("frozen plan raw digest mismatch")
    from t15_t16_reference import unique_pairs,no_nonfinite
    p=json.loads(FIXTURE.read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
    raw=json.dumps(p,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()
    if hashlib.sha256(raw).hexdigest()!=FIXTURE_SHA:raise ValueError("plan canonical mismatch")
    rows=[dict(label=r["root"]+":"+r["case"]+":"+r["arm"],dispatch_id=r["dispatch_id"],payload=r["payload"]) for r in p if r["payload"]["model"]==alias]
    if len(rows)!=12 or len({r["dispatch_id"] for r in rows})!=12:raise ValueError("bad roster")
    return rows

def self_test():
    for tag in MODELS:
        p=make_plan("b72arithmetic",MODELS[tag][1])
        assert len(p)==12 and len({r["dispatch_id"] for r in p})==12
        assert all(r["payload"]["cache_prompt"] is False and r["payload"]["max_tokens"]==768 and r["payload"]["seed"]==42 and r["payload"]["temperature"]==0 for r in p)
        assert all(set(r["payload"])=={"model","messages","temperature","seed","max_tokens","stream","cache_prompt"} for r in p)
    assert canonical_body("Insufficient information","b72arithmetic")
    assert canonical_body("Probability: 0.65","b72arithmetic")
    assert not canonical_body("Probability: 0.67","b72arithmetic")
    print("B72 frozen plan 12 prompts per model; oracle not opened; no inference")

def run(kind,tag):
    grammar=GRAMMAR
    if kind!="b72arithmetic": raise ValueError("B72 only")
    if any(ROOT.glob(f"probe-{kind}-{tag}-*")):raise ValueError("prior factor dispatch exists; do not retry")
    filename,alias,expected=MODELS[tag]; model=ROOT/filename
    if digest(model)!=expected: raise ValueError("model digest mismatch")
    preload = available()
    if preload < ({'1.7b':3,'8b':8}[tag] * 1024**3): raise RuntimeError('host memory preflight')
    with socket.socket() as sock: sock.bind(("127.0.0.1",17861))
    rows=make_plan(kind,alias)
    nonce=secrets.token_hex(16); root=ROOT/(f"probe-{kind}-{tag}-{nonce}"); root.mkdir()
    version=subprocess.run([str(SERVER),"--version"],capture_output=True,text=True,check=True)
    args=[str(SERVER),"-m",str(model),"--alias",alias,"--offline","--host","127.0.0.1","--port","17861",
          "--no-ui","--no-warmup","-ngl","0","-c","2048","-np","1","-t","4","-tb","4",
          "-b","2048","-ub","512","--seed","42","--reasoning","off","--reasoning-format","none",
          "--no-cache-prompt","--cache-ram","0","--grammar",grammar]
    key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(("LLAMA_ARG_","HF_TOKEN","LLAMA_API_KEY"))}
    env["LLAMA_API_KEY"]=key
    dump(root/"plan.json",rows)
    dump(root/"metadata.json",dict(kind=kind,model=tag,model_sha256=expected,fixture_sha256=FIXTURE_SHA,runner_sha256=digest(Path(__file__)),
        runtime=(version.stdout+version.stderr).strip(),command=args,grammar=grammar,scope="method-development/evaluation partition only; no AI model training",
        human_ground_truth=False,acceptance_claimed=False,planned=len(rows)))
    def request(endpoint,payload=None,timeout=5):
        h={"Authorization":"Bearer "+key}
        if payload is not None: h["Content-Type"]="application/json"
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode("utf-8"),headers=h)
        with OPENER.open(req,timeout=timeout) as res: return res.read()
    output=[]; stopped=False; guard=threading.Event(); stop_watch=threading.Event(); mem_samples=[]
    with (root/"server.log").open("xb") as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not stop_watch.wait(1):
                if proc.poll() is not None: break
                try: n=available(); mem_samples.append(n); safe=n>=1024**3
                except Exception: safe=False
                if not safe: guard.set(); proc.terminate(); break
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
            try:
                props=json.loads(request("/props")); props.pop("model_path",None); dump(root/"server_props.json",props)
            except (OSError,ValueError) as ex: dump(root/"server_props_unavailable.json",{"error":str(ex)})
            for row in rows:
                if guard.is_set() or available()<1024**3: stopped=True; break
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
        finally:
            stop_watch.set(); watcher.join(timeout=5)
            if proc.poll() is None: proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
    sent={r["dispatch_id"] for r in output}
    result=dict(planned=len(rows),observed=len(output),technical_stop=stopped,rows=output,
        not_observed=[r["label"] for r in rows if r["dispatch_id"] not in sent],acceptance_claimed=False,host_preload_bytes=preload,min_host_bytes=min(mem_samples,default=None),resource_guard=guard.is_set())
    dump(root/"report.json",result)
    print(json.dumps(dict(output=str(root),observed=len(output),planned=len(rows),technical_stop=stopped),ensure_ascii=True))
    return not stopped

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--self-test",action="store_true");a.add_argument("--start-approved",action="store_true")
    a.add_argument("--kind",choices=("b72arithmetic",),default="b72arithmetic");a.add_argument("--model",choices=MODELS,default="8b")
    a=a.parse_args()
    if a.self_test: self_test()
    elif a.start_approved: raise SystemExit(0 if run(a.kind,a.model) else 2)
    else: raise SystemExit("Pass --start-approved only after preregistration")
