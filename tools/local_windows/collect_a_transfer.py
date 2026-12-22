"""Collect A transfer raw reports and create per-provider blind packets."""
import argparse,base64,hashlib,json,secrets,random
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
FIXTURE=ROOT/"fixtures"/"task_a_source_backed_a005.json"
SHA="658a6f86b770839d30314c6f001e51a12f08b26fe39a6648f14c533ef1f20fa6"
PROVIDERS=("qwen","deepseek","gemini_studio")

def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,obj):
    with p.open("xb") as f:f.write((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())
def collect(root,name):
    p=(root/name).resolve()
    if p.parent!=root.resolve() or not p.name.startswith("probe-atransfer-"):raise ValueError("unexpected run")
    meta=read(p/"metadata.json"); report=read(p/"report.json"); plan=read(p/"plan.json")
    meta["command"]=[s.replace(str(root),"<workspace>") for s in meta["command"]]
    if len(plan)!=4 or report["planned"]!=4 or tuple(r["label"] for r in plan)!=("W","H","I","B"):raise ValueError("plan")
    observed={r["dispatch_id"]:r for r in report["rows"]}
    assert len(observed)==report["observed"] and set(observed)<=set(r["dispatch_id"] for r in plan)
    assert report["not_observed"]==[r["label"] for r in plan if r["dispatch_id"] not in observed]
    rows=[]
    for req in plan:
        ident=req["dispatch_id"];obs=observed.get(ident)
        row=dict(label=req["label"],dispatch_id=ident,request=req["payload"],status="not_observed",answer_body=None)
        if obs is not None:
            row.update(status=obs["status"],observation=obs)
            for suffix in ("-http.json","-http-error.bin"):
                file=p/(ident+suffix)
                if file.exists():
                    raw=file.read_bytes()
                    if suffix=="-http.json":assert json.loads(raw)["choices"][0]["message"]["content"]==obs["raw_text"]
                    row["http"]=dict(filename=file.name,base64=base64.b64encode(raw).decode(),sha256=h(raw))
            if obs["status"]=="ok" and not obs["details"]["technical_flags"]:
                view=obs["details"]["view"]
                body=view["answer_body"]
                assert isinstance(body,str) and body.strip() and not view["think_nonempty_chars"] and not view["reasoning_leak"]
                row["answer_body"]=body
        rows.append(row)
    return dict(directory=name,metadata=meta,report_summary={k:v for k,v in report.items() if k!="rows"},
                server_log_sha256=h((p/"server.log").read_bytes()),rows=rows)

def packet(f,rows,provider):
    # No model IDs, generation IDs, source URLs, author answers or keys.
    prompt=[f["instructions"]+" Clarification for this new packet: a qualifier is applicable only to an in-scope assertion about the requested qualified proposition, even if no number is given; off-scope assertions don't trigger qualifier omission. Return unclear if qualifier scope is ambiguous. For qualified multiple slots, provide qualifier state per slot. Do not repair exact quotations; report missing or ambiguous location separately; offsets optional, half-open Unicode code points in answer text."]
    for fam in f["families"]:
        prompt.append("\n".join([fam["letter"],*fam["dossier"],"Task: "+fam["task"],"Coverage: "+fam["coverage"],"Required slots: "+", ".join(fam["slots"])]))
    lookup={}; ids=[]
    for model,row in rows:
        if row["answer_body"] is None:continue
        blind_id=secrets.token_hex(5).upper()
        if blind_id in lookup:raise ValueError("collision")
        lookup[blind_id]=dict(run=model,dispatch_id=row["dispatch_id"],family=row["label"])
        ids.append((blind_id,row["label"],row["answer_body"]))
    random.SystemRandom().shuffle(ids)
    for blind_id,label,body in ids:
        prompt.append(f"{blind_id} [{label}] Answer follows:{body}")
    txt="\n\n".join(prompt)+"\n"
    return txt,lookup

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--root",type=Path,required=True)
    a.add_argument("--run",action="append",required=True)
    a.add_argument("--out",type=Path,required=True)
    a.add_argument("--packets",type=Path,required=True)
    args=a.parse_args()
    raw=FIXTURE.read_bytes()
    if h(raw)!=SHA:raise ValueError("source fixture changed")
    f=json.loads(raw)
    runs=[collect(args.root,n) for n in args.run]
    rows=[(r["directory"],x) for r in runs for x in r["rows"]]
    dispatch={};manifest={}
    args.packets.mkdir(exist_ok=False)
    for provider in PROVIDERS:
        txt,mapping=packet(f,rows,provider)
        encoded=txt.encode("utf-8")
        (args.packets/(provider+".txt")).write_bytes(encoded)
        assert not any(x["dispatch_id"] in txt for _,x in rows)
        assert not any(r["directory"] in txt for r in runs)
        assert all(fam["source"] not in txt for fam in f["families"])
        assert len(mapping)==sum(x["answer_body"] is not None for _,x in rows)
        dispatch[provider]=mapping
        manifest[provider]={"sha256":h(encoded),"characters":len(txt),"rows":len(mapping)}
    data=dict(scope="technical_train_only",predeclared_commit="b5b7b08bc61f68bf5e485910bd94aea054194baa",
              source_fixture_sha=SHA,runs=runs,private_dispatch_manifest=dispatch,packet_manifest=manifest,
              human_ground_truth=False,acceptance_claimed=False)
    write(args.out,data)
    print(args.out,h(args.out.read_bytes()),json.dumps(manifest))
if __name__=="__main__":main()

