"""Append-only A004 named-slot backfill; ten existing official fact cases only."""
import hashlib,json,random,secrets,re
from pathlib import Path
from collections import Counter
from ac_runner_field_dev01 import spans
from a_source_rights_reference import review_methodology
from t15_t16_reference import unique_pairs,no_nonfinite
BASE=Path(__file__).parent
SOURCE="fixtures/task_a_source_backed_a004.json"
PLAN="evidence/v36_a004_backfill_wave2_plan_2026-12-23.json"
PROVIDERS=("qwen","deepseek","studio")
ROOTS={"census_2020_apportionment","eia_electricity_2023_feb2024"}
RULES="""Technical mathematical-methodology evaluation only, no AI model training. Read each mini-dossier as a closed text, its original task, and its candidate answer. Assess coverage of each of the two named required slots independently: P=present if the answer gives the requested kind of information in the correct role, even if the numeric value is wrong; M=missing if the slot is absent or given for a different scope; U=unclear if you cannot decide. For P supply the exact contiguous substring of the candidate answer that covers that particular slot, preserving characters and punctuation; for M or U supply NONE. Do not repair missing slots using the dossier. No external knowledge, no evaluation of factual truth, no previous labels or guesses. Exactly one line for every ID, in this format: ID|P/M/U|exact quote or NONE|P/M/U|exact quote or NONE. The two states are in the displayed order of slots. No markdown or prose. """
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def frozen():
    raw=(BASE/SOURCE).read_bytes();f=json.loads(raw);families={x["letter"]:x for x in f["families"]};out={}
    for c in f["cases"]:
        fam=families[c["family"]]
        if fam["root"] not in ROOTS:continue
        rights=review_methodology(fam["root"])
        if rights["external_source_reuse_review"] or rights["model_training"]:raise ValueError("unexpected rights scope")
        if len(fam["slots"])!=2:raise ValueError("expected exactly two slots")
        out[c["id"]]=dict(root=fam["root"],dossier=fam["dossier"],task=fam["task"],slots=fam["slots"],coverage=fam["coverage"],answer=c["answer"],answer_sha256=sha(c["answer"].encode()))
    if len(out)!=10:raise ValueError("unexpected existing roster")
    return sha(raw),out
def make():
    source_hash,original=frozen();all_ids=set();dispatch={}; rng=random.SystemRandom()
    for p in PROVIDERS:
        order=list(original);rng.shuffle(order);rows=[];mapping={}
        for i in order:
            ident=secrets.token_hex(4).upper()
            if ident in all_ids:raise ValueError("collision")
            all_ids.add(ident);mapping[ident]=i
            r=original[i];rows.append(dict(id=ident,**{k:r[k] for k in ("dossier","task","slots","coverage","answer")}))
        dispatch[p]=dict(rows=rows,private_map=mapping)
    return dict(schema="A004_wave2_append_only_v1",source_sha256=source_hash,original_parent_cases=original,providers=dispatch,rules=RULES,planned_cases=10,planned_slots_per_provider=20,planned_slot_votes=60,existing_not_new_independent=True,holdout_touched=False,model_training=False,original_missing_preserved=True)
def validate(d):
    h,rows=frozen()
    if d.get("schema")!="A004_wave2_append_only_v1" or d.get("rules")!=RULES or d.get("planned_cases")!=10 or d.get("planned_slots_per_provider")!=20:raise ValueError("invalid wave schema, rules or denominators")
    if d["source_sha256"]!=h or d["original_parent_cases"]!=rows or not d["existing_not_new_independent"] or d["model_training"] or d["holdout_touched"] or not d["original_missing_preserved"]:raise ValueError("frozen plan mismatch")
    if set(d["providers"])!=set(PROVIDERS) or d["planned_slot_votes"]!=60:raise ValueError("unexpected roster")
    seen=set()
    for p,packet in d["providers"].items():
        m=packet["private_map"]
        if any(not isinstance(i,str) or re.fullmatch(r"[0-9A-F]{8}",i) is None for i in m):raise ValueError("invalid opaque dispatch ID")
        if len(m)!=10 or set(m.values())!=set(rows) or len(packet["rows"])!=10 or set(m)!={r["id"] for r in packet["rows"]} or seen&set(m):raise ValueError("invalid dispatch mapping")
        seen.update(m)
        for r in packet["rows"]:
            expected={k:rows[m[r["id"]]][k] for k in ("dossier","task","slots","coverage","answer")}
            if r!={"id":r["id"],**expected}:raise ValueError("blind projection mismatch")
    return True
PLAN_CANONICAL_SHA="28f96f0533737999fb5e6fc90d6323f96663bbe33566f59665d896bc9dfd71bc"
def load_frozen_plan():
    d=json.loads((BASE/PLAN).read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
    if sha(canonical(d))!=PLAN_CANONICAL_SHA:raise ValueError("committed plan canonical hash mismatch")
    validate(d)
    return d

def prompt(d,p):
    validate(d)
    return d["rules"]+"\n"+json.dumps(d["providers"][p]["rows"],ensure_ascii=False,indent=2)
def parse(text,packet):
    ids={r["id"]:r for r in packet["rows"]};out={}
    for line in text.splitlines():
        if not line.strip():continue
        parts=line.split("|")
        if len(parts)==5:
            for i in (0,1,3):parts[i]=parts[i].strip()
        if len(parts)!=5 or parts[0] not in ids or parts[0] in out:raise ValueError("invalid or duplicate row")
        ident=parts[0];row=ids[ident];slots=[]
        for i in range(2):
            state,quote=parts[1+2*i:3+2*i]
            if state not in ("P","M","U"):raise ValueError("invalid slot state")
            e=spans(row["answer"],quote) if quote!="NONE" else dict(status="not_supplied",spans=[])
            valid=(state=="P" and e["status"]=="exact_unique") or (state in ("M","U") and quote=="NONE")
            slots.append(dict(slot=row["slots"][i],state=state,quote=quote,evidence=e,contract_valid=valid))
        out[ident]=slots
    return out
def analyze(plan_obj,provider_texts):
    validate(plan_obj);all_rows=[];c=Counter(planned=60)
    if set(provider_texts)-set(PROVIDERS):raise ValueError("unexpected provider")
    for p in PROVIDERS:
        packet=plan_obj["providers"][p]
        parsed=parse(provider_texts[p],packet) if p in provider_texts else {}
        for bid,case in packet["private_map"].items():
            for i,slot in enumerate(plan_obj["original_parent_cases"][case]["slots"]):
                v=parsed.get(bid,[None,None])[i]
                c["observed"]+=v is not None
                qualified=v is not None and v["contract_valid"] and v["state"]!="U"
                c["qualified"]+=qualified
                all_rows.append(dict(provider=p,parent_case_id=case,blind_id=bid,slot=slot,root=plan_obj["original_parent_cases"][case]["root"],answer_sha256=plan_obj["original_parent_cases"][case]["answer_sha256"],is_backfill=True,is_new_independent_case=False,original_wave_missing_preserved=True,observation=v,qualified=qualified))
    return dict(counts=dict(c),rows=all_rows,original_132_missing_not_overwritten=True,model_training=False,human_gold=False)
if __name__=="__main__":
    d=make();validate(d)
    with (BASE/PLAN).open("x",encoding="utf8") as f:json.dump(d,f,ensure_ascii=True,indent=2);f.write("\n")
    for p in PROVIDERS:
        path=BASE/f"evidence/v36_a004_backfill_{p}_blind_2026-12-23.txt"
        with path.open("x",encoding="utf8") as f:f.write(prompt(d,p))
    print("10 existing cases, 20 slots/provider, 60 votes, no new independent cases")

