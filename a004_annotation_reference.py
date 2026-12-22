"""Strict comparison of transcribed A-004 blind verdict codes, not a semantic adjudicator."""
from pathlib import Path
import hashlib, json
from collections import Counter
ROOT=Path(__file__).parent

def compare(fixture, received):
    if set(received["providers"]) != set(fixture["dispatch_manifest"]):
        raise ValueError("provider set mismatch")
    key={r["id"]:r["author_key"] for r in fixture["cases"]}
    if len(key)!=len(fixture["cases"]):
        raise ValueError("duplicate key")
    ret={}
    for provider, dispatch in fixture["dispatch_manifest"].items():
        expected={r["blind_id"]:r["case_id"] for r in dispatch}
        if len(expected)!=len(dispatch) or set(expected.values())!=set(key):
            raise ValueError("manifest mismatch")
        provided={}
        for row in received["providers"][provider]["verdicts"]:
            if set(row)!={"blind_id","x","o","u"} or row["blind_id"] in provided:
                raise ValueError("invalid or duplicate verdict")
            x,o,u=row["x"],row["o"],row["u"]
            if x not in {"0","1","N"} or o not in {"0","1"} or u not in {"S","U"}:
                raise ValueError("invalid label")
            if (x=="N" and u!="U") or (x=="0" and u!="S"):
                raise ValueError("inconsistent diagnostic codes")
            provided[row["blind_id"]]=x+o+u
        if set(provided)!=set(expected):
            raise ValueError("missing or extra blind ID")
        mismatches=[{"case":c,"author":key[c],"observed":provided[b]} for b,c in expected.items() if provided[b]!=key[c]]
        ret[provider]={"observed":len(provided),"matched_author_key":len(provided)-len(mismatches),"mismatches":mismatches,"counts":dict(Counter(provided.values()))}
    return ret

if __name__=="__main__":
    raw=(ROOT/"fixtures"/"task_a_source_backed_a004.json").read_bytes()
    receipt=json.loads((ROOT/"evidence"/"v36_a004_machine_annotation_2026-12-22.json").read_bytes())
    if hashlib.sha256(raw).hexdigest()!=receipt["fixture_sha256"]:
        raise ValueError("fixture digest mismatch")
    score=compare(json.loads(raw),receipt)
    print(json.dumps(score,indent=2))
