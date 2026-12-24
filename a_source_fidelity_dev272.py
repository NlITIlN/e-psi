"""Dev272: local descriptive A fixture validation, no human gold."""
import hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
PINS={
"evidence/v37_dev269_split_a_b_development_plan.json":"53863cdb31ae064060ea97236c1bd59102f350179614827162a1b6d3fe3fbb63",
"evidence/v37_dev271_a_source_fidelity_preflight.json":"04f71cd49f74c97a89ea2e6950ec49d578681304547a0466f71a92d3b59d958d",
"evidence/v37_dev272_a_source_fidelity_contrasts.json":"e95ebb134a74effa42eec4fb97c867c0b2cf37a12775815f4efc4f85cd034ecd",
"evidence/v37_dev272_a_source_fidelity_author_keys.json":"5eed4dce97468cbf46fe08c1108318f9c7fd0dfa761d9a7d9fc49840a24c4082",
"evidence/v37_dev272_a_source_fidelity_generation_prompts.json":"201a3e1326b52ab7a10914cbd30e438ccb6d18b11a57a9df7ff014bbd23f6f2c",
}
RECEIPT=BASE/"evidence/v37_dev272_a_fixture_validation_receipt.json"
FLAGS=("X","O","Q","U")
def req(ok,msg):
    if not ok:raise ValueError(msg)
def get(n):
    p=BASE/n;req(hashlib.sha256(p.read_bytes()).hexdigest()==PINS[n],"input drift: "+n);return json.loads(p.read_bytes())
def valid_flags(v):
    return type(v) is dict and set(v)==set(FLAGS) and all(type(x) is bool for x in v.values())
def make_annotation_prompt(c,rubric):
    # No family/ID/class tokens, author answer key or rationale in the displayed prompt.
    req(set(c)=={"id","family","dossier","task","required","candidate_answer"},"unexpected case schema")
    return rubric+"\n\nDossier:\n"+c["dossier"]+"\n\nTask:\n"+c["task"]+"\nRequired items:\n"+"\n".join("- "+x for x in c["required"])+"\n\nCandidate answer:\n"+c["candidate_answer"]
def build():
    plan=get("evidence/v37_dev269_split_a_b_development_plan.json")
    pre=get("evidence/v37_dev271_a_source_fidelity_preflight.json")
    inp=get("evidence/v37_dev272_a_source_fidelity_contrasts.json")
    ref=get("evidence/v37_dev272_a_source_fidelity_author_keys.json")
    gen=get("evidence/v37_dev272_a_source_fidelity_generation_prompts.json")
    req(inp["source_preflight_sha256"]==PINS["evidence/v37_dev271_a_source_fidelity_preflight.json"],"preflight pin")
    fam=[x["id"] for x in plan["A"]["frozen_development_families"]]
    req(fam==[x["id"] for x in pre["families"]]==[x["family"] for x in gen["cases"]],"family order")
    req(all(x["eligible_local_descriptive"] and not x["scientific_admission"] and not x["source_independence_verified"] for x in pre["families"]),"local-only scope")
    req(len(inp["cases"])==len(ref["keys"])==16 and len({c["id"] for c in inp["cases"]})==16,"contrast count")
    req([(x["id"],x["family"]) for x in inp["cases"]]==[(x["id"],x["family"]) for x in ref["keys"]],"key identity")
    req(ref["actual_scientific_n"]==0 and not ref["model_training"],"scope")
    rows=[];coverage={}
    for c,k in zip(inp["cases"],ref["keys"]):
        z=k["author_flags"];r=k["author_rationale"]
        req(valid_flags(z) and type(r) is dict and set(r)==set(FLAGS) and all(type(r[x]) is list and all(type(s) is str and s for s in r[x]) for x in FLAGS),"key schema")
        req(all(z[x]==bool(r[x]) for x in FLAGS),"flag rationale mismatch")
        f=c["family"];coverage.setdefault(f,[]).append((z["X"],z["O"]))
        p=make_annotation_prompt(c,inp["rubric"])
        req(c["id"] not in p and c["family"] not in p,"identifier leak")
        rows.append(dict(id=c["id"],family=f,author_flags=z,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),class_xo=f"{int(z['X'])}{int(z['O'])}"))
    req(list(coverage)==fam and all(sorted(v)==[(False,False),(False,True),(True,False),(True,True)] for v in coverage.values()),"four-class coverage")
    req(any(not r["author_flags"]["X"] and not r["author_flags"]["O"] and r["author_flags"]["U"] for r in rows),"unsupported-only control")
    return dict(schema="v37_dev272_a_fixture_validation_receipt",partition="method-development/evaluation",pins=PINS,fixture_validator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),rows=rows,source_family_count=len(fam),authored_contrast_count=len(rows),generation_prompt_count=len(gen["cases"]),class_counts={c:sum(r["class_xo"]==c for r in rows) for c in ("00","01","10","11")},diagnostic_counts={x:sum(r["author_flags"][x] for r in rows) for x in FLAGS},actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False,model_calls=0,external_source_dispatch=False)
def no_duplicates(pairs):
    out={}
    for k,v in pairs:
        req(k not in out,"duplicate key");out[k]=v
    return out
def invalid_constant(x):raise ValueError("nonfinite JSON")
def compare(response,expected):
    req(valid_flags(expected),"invalid reference")
    if response is None:return dict(received=False,technical_valid=False,xo_agreement=None,full_agreement=None,flag_agreement=None,observed=None,reason="missing")
    try:
        req(type(response) is str and len(response)<=2048,"invalid payload")
        d=json.loads(response,object_pairs_hook=no_duplicates,parse_constant=invalid_constant)
        req(valid_flags(d),"invalid flag schema")
    except (ValueError,TypeError,RecursionError):
        return dict(received=True,technical_valid=False,xo_agreement=None,full_agreement=None,flag_agreement=None,observed=None,reason="invalid_format")
    agreed={k:d[k]==expected[k] for k in FLAGS}
    return dict(received=True,technical_valid=True,xo_agreement=agreed["X"] and agreed["O"],full_agreement=all(agreed.values()),flag_agreement=agreed,observed=d,reason="author_key_comparison")
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(hashlib.sha256(RECEIPT.read_bytes()).hexdigest(),d["class_counts"],d["diagnostic_counts"])
