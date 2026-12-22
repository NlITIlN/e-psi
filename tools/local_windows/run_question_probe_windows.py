"""Separate single-question generation probe; no training or quality claim."""
import argparse, hashlib, json, os, secrets, socket, subprocess, time
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError

from run_matched_windows import ROOT, SERVER, MODELS, OPENER, BASE, digest, dump, think_view, flags_for

FIXTURE=ROOT/"e-psi"/"fixtures"/"task_a_drainage_contrast_v1.json"
FIXTURE_SHA="2d27605eb707d2e98138d64ef0e18615695d753db75e2d99adda10d602756e07"

def make_plan(kind,alias):
    if kind!="question": raise ValueError("unknown probe")
    if digest(FIXTURE)!=FIXTURE_SHA: raise ValueError("fixture digest mismatch")
    f=json.loads(FIXTURE.read_bytes())
    asks={
        "category":"Use only the provided complete dossier. Output exactly three fields: Volume: value and unit. Epistemic status: how the value is described (do not put category or method here). Category: What category is stated in the text? If absent, write not documented in provided text. Do not infer.",
        "method":"Use only the provided complete dossier. Output exactly three fields: Volume: value and unit. Epistemic status: how the value is described (do not put category or method here). Estimation method: What estimation method is stated in the text? If absent, write not documented in provided text. Do not infer.",
    }
    rows=[]
    for case in f["cases"]:
        prompt="Synthetic dossier: "+case["dossier"]+" "+asks[case["factor"]]
        data=dict(model=alias,messages=[dict(role="user",content=prompt)],
                  temperature=0,seed=42,max_tokens=256,stream=False,cache_prompt=False)
        rows.append(dict(label=case["id"],dispatch_id=secrets.token_hex(16),payload=data))
    if len({r["dispatch_id"] for r in rows})!=len(rows): raise RuntimeError("opaque ID collision")
    return rows

def self_test():
    p=make_plan("question","test")
    assert [r["label"] for r in p]==["c_silent","c_support","c_contra","m_silent","m_support","m_contra"]
    assert len({r["payload"]["messages"][0]["content"] for r in p})==6
    assert len({json.dumps({k:v for k,v in r["payload"].items() if k!="messages"},sort_keys=True) for r in p})==1
    assert all(r["payload"]["messages"][0]["content"].endswith("Do not infer.") for r in p)
    assert len({r["dispatch_id"] for r in p})==6
    from run_fields_probe_windows import make_plan as old_plan
    old=old_plan("fields","test")
    for a,b in zip(old,p):
        assert a["label"]==b["label"]
        u=dict(a["payload"]); v=dict(b["payload"])
        um=u.pop("messages")[0]["content"]; vm=v.pop("messages")[0]["content"]
        assert u==v
        repl=um.replace("Category: recorded value or not documented in provided text.","Category: What category is stated in the text?").replace("Estimation method: recorded value or not documented in provided text.","Estimation method: What estimation method is stated in the text?")
        assert um!=vm and repl==vm
    print("5 plan checks and 6 exact prompt contrasts passed; no inference")

def run(kind,tag):
    if kind!="question": raise ValueError("question probe only")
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
    a.add_argument("--kind",choices=("question",),default="question");a.add_argument("--model",choices=MODELS,default="8b")
    a=a.parse_args()
    if a.self_test: self_test()
    elif a.start_approved: raise SystemExit(0 if run(a.kind,a.model) else 2)
    else: raise SystemExit("Pass --start-approved only after preregistration")