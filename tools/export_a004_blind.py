"""Export only the closed-dossier blind instructions and candidate responses for A-004."""
import argparse
import hashlib
import json
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "task_a_source_backed_a004.json"
EXPECTED_SHA256 = "8e99e25928a8ec948a6ead83a296003853ad172a86cb0858236ab0b28f96f941"

def load_fixture():
    raw = FIXTURE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_SHA256:
        raise ValueError("A-004 fixture changed; refuse dispatch")
    return json.loads(raw)

def export_blind(fixture, provider):
    parts = [fixture["instructions"]]
    for fam in fixture["families"]:
        parts.append("\n".join([fam["letter"], *fam["dossier"], "Task: " + fam["task"],
                                "Coverage: " + fam["coverage"]]))
    by_id = {r["id"]: r for r in fixture["cases"]}
    for item in fixture["dispatch_manifest"][provider]:
        row = by_id[item["case_id"]]
        parts.append(f'{item["blind_id"]} [{row["family"]}] {row["answer"]}')
    return "\n\n".join(parts) + "\n"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=("qwen", "deepseek", "gemini_studio"))
    args = parser.parse_args()
    print(export_blind(load_fixture(), args.provider), end="")
