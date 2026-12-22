"""Controlled matched local smoke. Invocation requires --start-approved; --self-test never runs inference."""
from pathlib import Path
import argparse, hashlib, json, os, re, secrets, socket, subprocess, sys, time
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parent
SERVER=ROOT/"llama-b13171"/"llama-server.exe"
FIXTURE=ROOT/"e-psi"/"fixtures"/"local_interface_smoke_v1.json"
FIXTURE_SHA="297350b3c28024d2d0501b343795e28cbf7044dedaec15766a0c6188ac42f379"
MODELS={
 "1.7b":("Qwen3-1.7B-Q4_K_M.gguf","qwen3-1.7b-q4km","d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5"),
 "8b":("Qwen3-8B-Q4_K_M.gguf","qwen3-8b-q4km","a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b")}
BASE="http://127.0.0.1:17861"
OPENER=build_opener(ProxyHandler({}))
sys.path.insert(0,str(ROOT/"e-psi"))
from local_interface_smoke import prepare, verify_dispatch, collect, read_json_string

def digest(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def dump(path,obj):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,ensure_ascii=True,indent=2,allow_nan=False); f.write("\n")
def think_view(raw,separate=None):
    """Preserve raw and offset; split only a well-formed leading wrapper. Never drop other content silently."""
    prefix=re.match(r"\A[ \t\r\n]*<think>(.*?)</think>",raw,flags=re.DOTALL)
    body=raw[prefix.end():] if prefix else raw
    think=prefix.group(1) if prefix else ""
    unexpected=bool(re.search(r"</?think>",body,re.I))
    separate_nonempty=bool(isinstance(separate,str) and separate.strip())
    return dict(answer_body=body,body_start=prefix.end() if prefix else 0,
                raw_think=think if prefix else None,think_nonempty_chars=sum(not c.isspace() for c in think),
                reasoning_leak=bool(think.strip() or separate_nonempty),malformed_or_embedded_think=unexpected,
                separate_reasoning=separate)
def flags_for(record,details):
    flags=[]
    if record["status"]!="ok": flags.append("transport_"+record["status"])
    if record["status"]=="ok":
        usage=details.get("usage")
        count=usage.get("prompt_tokens_details",{}).get("cached_tokens") if isinstance(usage,dict) and isinstance(usage.get("prompt_tokens_details"),dict) else None
        if type(count) is not int or count < 0: flags.append("cache_status_unobserved")
        elif count: flags.append("unexpected_cached_tokens")
        v=details.get("view",{})
        if v.get("reasoning_leak"): flags.append("reasoning_leak")
        if v.get("malformed_or_embedded_think"): flags.append("unexpected_think_wrapper")
        if not v.get("answer_body","").strip(): flags.append("empty_final_body")
    return flags
def selftest():
    s="<think>\n\n</think>\n\n42 W"
    v=think_view(s); assert s[v["body_start"]:]==v["answer_body"] and v["answer_body"].strip()=="42 W" and not v["reasoning_leak"]
    assert think_view("<think>non-empty</think>42 W")["reasoning_leak"]
    assert think_view("text <think>")["malformed_or_embedded_think"]
    assert think_view("42 W","reasoning")["reasoning_leak"]
    assert not flags_for({"status":"ok"},{"usage":{"prompt_tokens_details":{"cached_tokens":0}},"view":v})
    assert "cache_status_unobserved" in flags_for({"status":"ok"},{"usage":{},"view":v})
    assert "unexpected_cached_tokens" in flags_for({"status":"ok"},{"usage":{"prompt_tokens_details":{"cached_tokens":1}},"view":v})
    assert flags_for({"status":"truncated"},{})==["transport_truncated"]
    print("8 control checks passed; no inference")
def run(model_tag,order,seed,threads):
    filename,alias,expected=MODELS[model_tag]
    model=ROOT/filename
    if digest(model)!=expected or digest(FIXTURE)!=FIXTURE_SHA: raise ValueError("Artifact digest mismatch")
    with socket.socket() as sock: sock.bind(("127.0.0.1",17861))
    public,private=prepare()
    public.sort(key=lambda row: private["lineage"][row["dispatch_id"]],reverse=order=="reverse")
    verify_dispatch(private,public)
    root=ROOT/("matched-"+model_tag+"-"+private["run_id"]); root.mkdir()
    dump(root/"private_plan.json",private); dump(root/"public_dispatch.json",public)
    version=subprocess.run([str(SERVER),"--version"],capture_output=True,text=True,check=True)
    # Documented defaults b2048, ub512, tb=threads made explicit. Identical request sampling to previous cold run.
    args=[str(SERVER),"-m",str(model),"--alias",alias,"--offline","--host","127.0.0.1","--port","17861",
          "--no-ui","--no-warmup","-ngl","0","-c","2048","-np","1","-t",str(threads),"-tb",str(threads),
          "-b","2048","-ub","512","--seed",str(seed),"--reasoning","off","--reasoning-format","none",
          "--no-cache-prompt","--cache-ram","0"]
    key=secrets.token_urlsafe(32)
    environment={**os.environ,"LLAMA_API_KEY":key}
    # Avoid inherited llama/HF config altering model/routing. Only preserve the new ephemeral local auth key.
    environment={k:v for k,v in environment.items() if not (k.upper().startswith(("LLAMA_ARG_","HF_TOKEN","LLAMA_API_KEY")) and k.upper()!="LLAMA_API_KEY")}
    dump(root/"run_metadata.json",dict(model_sha256=expected,fixture_sha256=FIXTURE_SHA,runtime=(version.stdout+version.stderr).strip(),
                                     command=args,order=order,sampling=dict(temperature=0,seed=seed,max_tokens=256,cache_prompt=False),
                                     backend="CPU",scope="technical_train_only",human_ground_truth=False,acceptance_claimed=False,
                                     ephemeral_loopback_auth=True))
    def request(endpoint,payload=None,timeout=5):
        h={"Authorization":"Bearer "+key}
        if payload is not None: h["Content-Type"]="application/json"
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode("utf-8"),headers=h)
        with OPENER.open(req,timeout=timeout) as res: return res.read()
    replies=[]; stops=[]
    with (root/"server.log").open("xb") as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=environment,creationflags=subprocess.CREATE_NO_WINDOW)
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
                props=read_json_string(request("/props")); props.pop("model_path",None)
                dump(root/"server_props.json",props)
            except (OSError,ValueError) as ex: dump(root/"server_props_unavailable.json",{"error":str(ex)})
            with (root/"responses.jsonl").open("x",encoding="utf-8",newline="\n") as trace:
                for row in public:
                    ident=row["dispatch_id"]; payload=dict(model=alias,messages=[dict(role="user",content=row["prompt"])],
                             temperature=0,seed=seed,max_tokens=256,stream=False,cache_prompt=False)
                    dump(root/(ident+"-request.json"),payload)
                    start=time.monotonic(); raw=None; status="error"; details={}
                    try:
                        data=request("/v1/chat/completions",payload,180)
                        (root/(ident+"-http.json")).write_bytes(data); result=read_json_string(data)
                        choice=result["choices"][0]; msg=choice["message"]; raw=msg.get("content")
                        finish=choice.get("finish_reason")
                        details.update(finish_reason=finish,usage=result.get("usage"),timings=result.get("timings"))
                        if type(raw) is not str: raw=None
                        if raw is not None: details["view"]=think_view(raw,msg.get("reasoning_content"))
                        if finish=="length": status="truncated"
                        elif finish=="stop" and raw and raw.strip(): status="ok"
                    except HTTPError as ex:
                        details["http_status"]=ex.code; (root/(ident+"-http-error.bin")).write_bytes(ex.read())
                    except TimeoutError as ex:
                        status="timeout"; raw=None; details["error"]=str(ex)
                    except Exception as ex: details["error"]=repr(ex)
                    rec=dict(run_id=row["run_id"],dispatch_id=ident,status=status,raw_text=raw)
                    trace.write(json.dumps(rec,ensure_ascii=True,allow_nan=False)+"\n"); trace.flush(); replies.append(rec)
                    details["seconds"]=time.monotonic()-start; details["technical_flags"]=flags_for(rec,details)
                    dump(root/(ident+"-timing.json"),details)
                    if details["technical_flags"]:
                        stops.append({"dispatch_id":ident,"reasons":details["technical_flags"]}); break
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
    report=collect(private,replies); dump(root/"report.json",report)
    dump(root/"technical_stops.json",stops)
    print(json.dumps(dict(output=str(root),counts=report["counts"],received=report["received"],planned=report["planned"],technical_stops=stops,acceptance_claimed=False),ensure_ascii=True))
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--self-test",action="store_true");a.add_argument("--start-approved",action="store_true")
    a.add_argument("--model",choices=MODELS,default="8b");a.add_argument("--order",choices=("forward","reverse"),default="forward")
    a.add_argument("--threads",type=int,choices=(1,4),default=4);a.add_argument("--seed",type=int,default=42)
    a=a.parse_args()
    if a.self_test: selftest()
    elif a.start_approved: run(a.model,a.order,a.seed,a.threads)
    else: raise SystemExit("Pass --start-approved only after review gate")
