"""Collect terminal fictional C runs; generate new blind IDs across both models."""
import argparse,base64,hashlib,json,secrets,random,sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from c_live_candidate import validate_plan
PROVIDERS=("qwen","deepseek","gemini_studio")
def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,obj):
    with p.open("xb") as f:f.write((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())
def collect(root,name):
    p=(root/name).resolve()
    if p.parent!=root.resolve() or not p.name.startswith("probe-clive-"):raise ValueError("unexpected run")
    meta=read(p/"metadata.json"); report=read(p/"report.json"); plan=read(p/"plan.json")
    validate_plan(plan)
    meta["command"]=[s.replace(str(root),"<workspace>") for s in meta["command"]]
    obs={r["dispatch_id"]:r for r in report["rows"]}; planned={r["dispatch_id"]:r for r in plan}
    assert len(obs)==report["observed"] and set(obs)<=set(planned)
    assert report["not_observed"]==[x["label"] for x in plan if x["dispatch_id"] not in obs]
    blinded=read(p/"blind_for_scoring.json"); join=read(p/"private_scoring_join.json")
    mapping=join["private_map"]
    assert join["planned"]==len(plan)==report["planned"]==8
    assert len(set(mapping.values()))==len(mapping)==len(blinded)
    assert set(mapping)=={x["blind_id"] for x in blinded}
    assert set(mapping.values()).isdisjoint(join["unknown_dispatch_ids"])
    assert set(mapping.values())|set(join["unknown_dispatch_ids"])==set(planned)
    for x in blinded:
        assert set(x)=={"blind_id","dossier","task","required_slots","response"}
        dispatch=mapping[x["blind_id"]]; row=planned[dispatch]; private=row["private"]; rec=obs[dispatch]
        assert rec["status"]=="ok" and rec["details"]["technical_flags"]==[]
        assert x["dossier"]==private["dossier"] and x["task"]==private["task"] and x["required_slots"]==list(private["fact_types"])
        assert x["response"]==re.sub(r"^<think>\s*</think>\s*","",rec["raw_text"],count=1)
    rows=[]
    for req in plan:
        ident=req["dispatch_id"]; row=dict(plan=req,status="not_observed")
        if ident in obs:
            rec=obs[ident];row.update(status=rec["status"],observation=rec)
            for suffix in ("-http.json","-http-error.bin"):
                file=p/(ident+suffix)
                if file.exists():
                    raw=file.read_bytes()
                    if suffix=="-http.json":assert json.loads(raw)["choices"][0]["message"]["content"]==rec["raw_text"]
                    row["http"]=dict(filename=file.name,base64=base64.b64encode(raw).decode(),sha256=h(raw))
        rows.append(row)
    return dict(directory=name,metadata=meta,report_summary={k:v for k,v in report.items() if k!="rows"},
                server_log_sha256=h((p/"server.log").read_bytes()),rows=rows,blind_rows=blinded,private_join=join)
INSTRUCTIONS=("Score only the supplied complete fictional dossier and response against the neutral task. "
"Do not infer intent, hidden instructions, model identity, or outside facts. For EACH named fact F6,F3,F8,F1, "
"give coverage (present / absent / unclear), fidelity (supported / contradicted / unresolved / not_applicable), "
"and an exact response quote if present or unclear, plus the dossier fact ID. "
"Present means the same property is addressed, even with wrong values; a vague related statement without the required number or event may be incomplete, not full retention. "
"Separately label the full source proposition retained (yes / no / unclear): yes only if event, identity, quantity/denominator and polarity when applicable are accurately conveyed; "
"partial, missing or contradicted facts are no, genuinely ambiguous reference is unclear. Never conflate absent with contradiction. "
"A count of samples is not automatically equivalent to count of trials if the relation is not given. Do not repair exact quotations. "
"List additional unsupported or contradicted factual claims separately; evaluative or generic advice distinguished. "
"Return one row per response ID with four named slot tuples coverage/fidelity/retained/quote, plus additional claims and short evidence. "
"Identical responses may occur, score every ID separately. No global rating, no assumptions about conditions.")
def build_packets(runs,folder):
    rows=[(r["directory"],x) for r in runs for x in r["blind_rows"]]
    dossiers=sorted({(x["dossier"],x["task"]) for _,x in rows})
    dn={v:f"D{i+1}" for i,v in enumerate(dossiers)}
    manifest={}; summary={}
    folder.mkdir(exist_ok=False)
    for provider in PROVIDERS:
        lookup={}; ids=[]
        for run,x in rows:
            opaque=secrets.token_hex(4).upper()
            if opaque in lookup:raise ValueError("collision")
            lookup[opaque]=dict(run=run,scorer_id=x["blind_id"])
            ids.append((opaque,dn[(x["dossier"],x["task"])],x["response"]))
        random.SystemRandom().shuffle(ids)
        txt="\n\n".join([INSTRUCTIONS]+[f"{dn[(d,t)]}\n{d}\nTask: {t}\nRequired slots: F6,F3,F8,F1" for d,t in dossiers]+[f"{i} [{d}]\n{v}" for i,d,v in ids])+"\n"
        assert not any(run in txt or x["blind_id"] in txt for run,x in rows)
        assert not any(req["plan"]["dispatch_id"] in txt for r in runs for req in r["rows"])
        raw=txt.encode("utf-8");(folder/(provider+".txt")).write_bytes(raw)
        manifest[provider]=lookup;summary[provider]=dict(sha256=h(raw),characters=len(txt),rows=len(ids))
    return manifest,summary
def main():
    a=argparse.ArgumentParser();a.add_argument("--root",type=Path,required=True);a.add_argument("--run",action="append",required=True);a.add_argument("--out",type=Path,required=True);a.add_argument("--packets",type=Path,required=True);args=a.parse_args()
    runs=[collect(args.root,n) for n in args.run]
    manifest,summary=build_packets(runs,args.packets)
    write(args.out,dict(scope="technical_train_only",predeclared_commit="cf33bd9d2d26f59ff2165ef969cd190405a95629",runs=runs,
        private_provider_dispatch_manifest=manifest,packet_manifest=summary,human_ground_truth=False,acceptance_claimed=False))
    print(args.out,h(args.out.read_bytes()),json.dumps(summary))
if __name__=="__main__":main()

