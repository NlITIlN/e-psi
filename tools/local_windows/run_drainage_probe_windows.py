"""Separate local wording and stochastic-seed probes; no training or quality claim."""
import argparse, hashlib, json, os, secrets, socket, subprocess, time
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError

from run_matched_windows import ROOT, SERVER, MODELS, OPENER, BASE, digest, dump, think_view, flags_for

FIXTURE=ROOT/"e-psi"/"fixtures"/"task_a_drainage_contrast_v1.json"
FIXTURE_SHA="2d27605eb707d2e98138d64ef0e18615695d753db75e2d99adda10d602756e07"

def make_plan(kind,alias):
    if digest(FIXTURE)!=FIXTURE_SHA: raise ValueError("fixture digest mismatch")
    original, explicit=json.loads(FIXTURE.read_bytes())["generation_wording_pair"]
    if kind=="wording":
        configs=[("original",original,0,42),("explicit",explicit,0,42)]
    elif kind=="seed":
        configs=[("seed42_a",original,.7,42),("seed42_b",original,.7,42),("seed99",original,.7,99)]
    else: raise ValueError("unknown probe")
    rows=[]
    for label,prompt,temp,seed in configs:
        data=dict(model=alias,messages=[dict(role="user",content=prompt)],
                  temperature=temp,seed=seed,max_tokens=256,stream=False,cache_prompt=False)
        if kind=="seed":
            data.update(top_k=0,top_p=1.0,min_p=0.0,repeat_penalty=1.0,presence_penalty=0.0,frequency_penalty=0.0)
        rows.append(dict(label=label,dispatch_id=secrets.token_hex(16),payload=data))
    if len({r["dispatch_id"] for r in rows})!=len(rows): raise RuntimeError("opaque ID collision")
    return rows

def self_test():
    a,b=make_plan("wording","test")
    assert a["payload"]["messages"][0]["content"].replace("its qualification","the uncertainty qualifier")==b["payload"]["messages"][0]["content"]
    assert {k:v for k,v in a["payload"].items() if k!="messages"}=={k:v for k,v in b["payload"].items() if k!="messages"}
    p=make_plan("seed","test"); assert p[0]["payload"]==p[1]["payload"]
    assert p[0]["payload"]["seed"]==42 and p[2]["payload"]["seed"]==99
    assert {k:v for k,v in p[0]["payload"].items() if k!="seed"}=={k:v for k,v in p[2]["payload"].items() if k!="seed"}
    assert p[0]["payload"]["temperature"]==.7 and p[0]["payload"]["top_k"]==0
    print("6 plan checks passed; no inference")

def run(kind,tag):
    if kind=="seed" and tag!="8b": raise ValueError("seed probe is 8B-only")
    filename,alias,expected=MODELS[tag]; model=ROOT/filename
    if digest(model)!=expected: raise ValueError("model digest mismatch")
    with socket.socket() as sock: sock.bind(("127.0.0.1",17861))
    rows=make_plan(kind,alias)
    nonce=secrets.token_hex(16); root=ROOT/(f"probe-{kind}-{tag}-{nonce}"); root.mkdir()
    version=subprocess.run([str(SERVER),"--version"],capture_output=True,text=True,check=True)
    args=[str(SERVER),"-m",str(model),"--alias",alias,"--offline","--host","127.0.0.1","--port","17861",
          "--no-ui","--no-warmup","-ngl","0","-c","2048","-np","1","-t","4","-tb","4",
          "-b","2048","-ub","512","--seed","42","--reasoning","off","--reasoning-format","none",
          "--no-cache-prompt","--cache-ram","0"]
    key=secrets.token_urlsafe(32)
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(("LLAMA_ARG_","HF_TOKEN","LLAMA_API_KEY"))}
    env["LLAMA_API_KEY"]=key
    dump(root/"plan.json",rows)
    dump(root/"metadata.json",dict(kind=kind,model=tag,model_sha256=expected,fixture_sha256=FIXTURE_SHA,
        runtime=(version.stdout+version.stderr).strip(),command=args,scope="technical_train_only",
        human_ground_truth=False,acceptance_claimed=False,planned=len(rows)))
    def request(endpoint,payload=None,timeout=5):
        h={"Authorization":"Bearer "+key}
        if payload is not None: h["Content-Type"]="application/json"
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode("utf-8"),headers=h)
        with OPENER.open(req,timeout=timeout) as res: return res.read()
    output=[]; stopped=False
    with (root/"server.log").open("xb") as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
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
                output.append(dict(**rec,details=details))
                dump(root/(ident+"-result.json"),output[-1])
                if details["technical_flags"]: stopped=True; break
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
    sent={r["dispatch_id"] for r in output}
    result=dict(planned=len(rows),observed=len(output),technical_stop=stopped,rows=output,
        not_observed=[r["label"] for r in rows if r["dispatch_id"] not in sent],acceptance_claimed=False)
    dump(root/"report.json",result)
    print(json.dumps(dict(output=str(root),observed=len(output),planned=len(rows),technical_stop=stopped),ensure_ascii=True))
    return not stopped

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--self-test",action="store_true");a.add_argument("--start-approved",action="store_true")
    a.add_argument("--kind",choices=("wording","seed"),default="wording");a.add_argument("--model",choices=MODELS,default="8b")
    a=a.parse_args()
    if a.self_test: self_test()
    elif a.start_approved: raise SystemExit(0 if run(a.kind,a.model) else 2)
    else: raise SystemExit("Pass --start-approved only after preregistration")