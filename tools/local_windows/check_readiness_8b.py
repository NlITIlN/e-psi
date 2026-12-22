"""Check portable local inference installation without sending research prompts."""
import hashlib
import json
import socket
import subprocess
import time
import urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SERVER = ROOT / "llama-b13171" / "llama-server.exe"
MODEL = ROOT / "Qwen3-8B-Q4_K_M.gguf"
FIXTURE = ROOT / "e-psi" / "fixtures" / "local_interface_smoke_v1.json"
MODEL_SHA = "a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b"
FIXTURE_SHA = "297350b3c28024d2d0501b343795e28cbf7044dedaec15766a0c6188ac42f379"
BASE = "http://127.0.0.1:17861"
ARGS = [str(SERVER), "-m", str(MODEL), "--alias", "qwen3-8b-q4km", "--offline",
        "--host", "127.0.0.1", "--port", "17861", "--no-ui", "--no-warmup",
        "-ngl", "0", "-c", "2048", "-np", "1", "-t", "4", "--seed", "42",
        "--reasoning", "off", "--reasoning-format", "none"]
ARGS = [*ARGS, "--no-cache-prompt", "--cache-ram", "0"]
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def ready():
    if sha(MODEL) != MODEL_SHA: raise ValueError("model digest mismatch")
    if sha(FIXTURE) != FIXTURE_SHA: raise ValueError("fixture digest mismatch")
    version = subprocess.run([str(SERVER), "--version"], capture_output=True, text=True, check=True)
    with socket.socket() as sock: sock.bind(("127.0.0.1", 17861))
    run = ROOT / ("readiness-" + time.strftime("%Y%m%d-%H%M%S"))
    run.mkdir()
    with (run / "server.log").open("xb") as log:
        proc = subprocess.Popen(ARGS, stdout=log, stderr=subprocess.STDOUT,
                                cwd=SERVER.parent, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            cutoff = time.monotonic() + 180
            while time.monotonic() < cutoff:
                if proc.poll() is not None:
                    raise RuntimeError(f"server exited {proc.returncode}; see {run}")
                try:
                    with OPENER.open(BASE + "/health", timeout=2) as res: health = json.load(res)
                    if health.get("status") == "ok":
                        with OPENER.open(BASE + "/v1/models", timeout=4) as res: models = json.load(res)
                        if not any(m.get("id") == "qwen3-8b-q4km" for m in models["data"]):
                            raise RuntimeError("Unexpected model ID")
                        result = dict(health=health, model_list=models, model_sha256=MODEL_SHA,
                                      fixture_sha256=FIXTURE_SHA, runtime=(version.stdout + version.stderr).strip(),
                                      command=ARGS, real_research_prompts_sent=0)
                        (run / "readiness.json").write_text(json.dumps(result, indent=2, ensure_ascii=True), encoding="utf-8")
                        print(json.dumps(result, ensure_ascii=True))
                        return
                except (OSError, ValueError):
                    time.sleep(1)
            raise TimeoutError(f"health timeout; see {run}")
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
if __name__ == "__main__":
    ready()
