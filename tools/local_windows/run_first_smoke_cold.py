"""First E+Psi technical-only local inference; run only after owner authorizes."""
import hashlib
import json
import socket
import subprocess
import sys
import time
import urllib.error
from pathlib import Path
from check_readiness import ROOT, SERVER, MODEL, FIXTURE, MODEL_SHA, FIXTURE_SHA, BASE, ARGS, OPENER, sha

ARGS = [*ARGS, "--no-cache-prompt", "--cache-ram", "0"]
REPO = ROOT / "e-psi"
sys.path.insert(0, str(REPO))
from local_interface_smoke import prepare, verify_dispatch, collect, read_json_string

def dump(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=True, indent=2, allow_nan=False)
        f.write("\n")

def run():
    if sha(MODEL) != MODEL_SHA or sha(FIXTURE) != FIXTURE_SHA:
        raise ValueError("Artifact digest mismatch")
    with socket.socket() as sock: sock.bind(("127.0.0.1", 17861))
    public, private = prepare()
    verify_dispatch(private, public)
    root = ROOT / ("smoke-" + private["run_id"])
    root.mkdir()
    dump(root / "private_plan.json", private)
    dump(root / "public_dispatch.json", public)
    ver = subprocess.run([str(SERVER), "--version"], capture_output=True, text=True, check=True)
    metadata = dict(model_sha256=MODEL_SHA, fixture_sha256=FIXTURE_SHA, runtime=(ver.stdout + ver.stderr).strip(),
                    command=ARGS, sampling=dict(temperature=0, seed=42, max_tokens=256, cache_prompt=False), scope="technical_train_only",
                    acceptance_claimed=False, human_ground_truth=False)
    dump(root / "run_metadata.json", metadata)
    replies = []
    with (root / "server.log").open("xb") as log:
        proc = subprocess.Popen(ARGS, stdout=log, stderr=subprocess.STDOUT, cwd=SERVER.parent,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            cutoff = time.monotonic() + 180
            while time.monotonic() < cutoff:
                if proc.poll() is not None: raise RuntimeError(f"server exited {proc.returncode}")
                try:
                    with OPENER.open(BASE + "/health", timeout=2) as res: health = json.load(res)
                    if health.get("status") == "ok": break
                except (OSError, ValueError): time.sleep(1)
            else: raise TimeoutError("server health timeout")
            with OPENER.open(BASE + "/v1/models", timeout=5) as res:
                model_list = json.load(res)
            if not any(m.get("id") == "qwen3-1.7b-q4km" for m in model_list["data"]): raise RuntimeError("model alias mismatch")
            dump(root / "models.json", model_list)
            from urllib.request import Request
            with (root / "responses.jsonl").open("x", encoding="utf-8", newline="\n") as trace:
                for row in public:
                    ident=row["dispatch_id"]
                    payload=dict(model="qwen3-1.7b-q4km", messages=[dict(role="user",content=row["prompt"])],
                                 temperature=0, seed=42, max_tokens=256, stream=False, cache_prompt=False)
                    dump(root / (ident+"-request.json"),payload)
                    start=time.monotonic()
                    result=None
                    status="error"
                    raw=None
                    details={}
                    try:
                        req=Request(BASE+"/v1/chat/completions",data=json.dumps(payload,ensure_ascii=True).encode("utf-8"),
                                    headers={"Content-Type":"application/json"},method="POST")
                        with OPENER.open(req,timeout=180) as res:
                            data=res.read()
                        (root/(ident+"-http.json")).write_bytes(data)
                        result=read_json_string(data)
                        choice=result["choices"][0]
                        raw=choice["message"].get("content")
                        finish=choice.get("finish_reason")
                        details.update(finish_reason=finish, usage=result.get("usage"))
                        if type(raw) is not str: raw=None
                        if finish=="length": status="truncated"
                        elif finish=="stop" and raw and raw.strip(): status="ok"
                        else: status="error"
                    except urllib.error.HTTPError as ex:
                        details["http_status"]=ex.code
                        (root/(ident+"-http-error.bin")).write_bytes(ex.read())
                    except TimeoutError as ex:
                        details["error"]=str(ex)
                        status="timeout"
                        raw=None
                    except Exception as ex:
                        details["error"]=repr(ex)
                    record=dict(run_id=row["run_id"],dispatch_id=ident,status=status,raw_text=raw)
                    trace.write(json.dumps(record,ensure_ascii=True,allow_nan=False)+"\n")
                    trace.flush()
                    replies.append(record)
                    details["seconds"]=time.monotonic()-start
                    dump(root/(ident+"-timing.json"),details)
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    report=collect(private,replies)
    dump(root/"report.json",report)
    print(json.dumps(dict(output=str(root),counts=report["counts"], planned=report["planned"],received=report["received"],acceptance_claimed=False),ensure_ascii=True))
if __name__=="__main__":
    if sys.argv[1:] != ["--start-approved"]:
        raise SystemExit("Use --start-approved only after owner explicitly authorizes first run.")
    run()
