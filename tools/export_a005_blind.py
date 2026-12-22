"""Export only A-005 blind mini-dossiers, explicit named slots and candidate responses."""
import argparse
import hashlib
import json
from pathlib import Path
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "task_a_source_backed_a005.json"
EXPECTED_SHA256 = "658a6f86b770839d30314c6f001e51a12f08b26fe39a6648f14c533ef1f20fa6"
def load_fixture():
    raw=FIXTURE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_SHA256:
        raise ValueError("A-005 fixture changed; refuse dispatch")
    return json.loads(raw)
def export_blind(f,provider):
    parts=[f["instructions"]]
    for fam in f["families"]:
        lines=[fam["letter"],*fam["dossier"],"Task: "+fam["task"],"Coverage: "+fam["coverage"],"Required slots: "+", ".join(fam["slots"])]
        # The task already states what qualifier is requested, but the
        # exact author qualifier judgment (not the rule) stays private.
        parts.append("\n".join(lines))
    by_id={r["id"]:r for r in f["cases"]}
    for m in f["dispatch_manifest"][provider]:
        r=by_id[m["case_id"]]
        parts.append(f'{m["blind_id"]} [{r["family"]}] {r["answer"]}')
    return "\n\n".join(parts)+"\n"
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("provider",choices=("qwen","deepseek","gemini_studio"))
    print(export_blind(load_fixture(),p.parse_args().provider),end="")
