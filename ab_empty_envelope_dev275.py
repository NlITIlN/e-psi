"""Dev275: retrospective empty-envelope diagnostic only; strict Dev274 unchanged."""
import hashlib,json
from pathlib import Path
from fractions import Fraction
import b_exact_oracle_dev270 as b
import a_source_fidelity_dev272 as a
BASE=Path(__file__).resolve().parent
SRC=BASE/"evidence/v37_dev274_ab_4b_observation_score.json"
PIN="a9ee374f912aff31c542af8d9c82be2698550af2f158ed9220bf0211e1d204da"
PREFIX="<think>\n\n</think>\n\n"
OUT=BASE/"evidence/v37_dev275_empty_envelope_diagnostic.json"
def separate(raw):
    if type(raw) is not str or not raw.startswith(PREFIX):return None
    s=raw[len(PREFIX):]
    if not s.strip() or "<think>" in s or "</think>" in s:return None
    return s
def build():
    if hashlib.sha256(SRC.read_bytes()).hexdigest()!=PIN:raise ValueError("strict observation drift")
    d=json.loads(SRC.read_bytes());_,br=b.load_cases();bkeys={r["id"]:r for r in br};akeys={r["id"]:r["author_flags"] for r in a.get("evidence/v37_dev272_a_source_fidelity_author_keys.json")["keys"]}
    rows=[]
    for r in d["rows"]:
        body=separate(r["raw_text"]) if r["status"]=="ok" else None
        z=dict(id=r["id"],mode=r["mode"],strict_technical_valid=r["technical_valid"],exact_empty_prefix=body is not None,body_technical_valid=None,body_semantic_exact=None,body_author_xo_agreement=None,body_author_full_agreement=None,flag_agreement=None)
        if body is not None and r["mode"]=="B_exact":
            k=bkeys[r["id"]];ev=b.evaluate(body,k["response_kind"],tuple(Fraction(v) for v in k["author_expected"]))
            z.update(body_technical_valid=ev["technical_valid"],body_semantic_exact=ev["semantic_exact"],observed_exact=ev["observed"],expected_exact=k["author_expected"])
        elif body is not None and r["mode"]=="A_annotation":
            ev=a.compare(body,akeys[r["id"]]);z.update(body_technical_valid=ev["technical_valid"],body_author_xo_agreement=ev["xo_agreement"],body_author_full_agreement=ev["full_agreement"],flag_agreement=ev["flag_agreement"],observed_flags=ev["observed"],author_flags=akeys[r["id"]])
        rows.append(z)
    counts={}
    for mode in ("B_exact","A_annotation","A_generation"):
        rr=[r for r in rows if r["mode"]==mode];vv=[r for r in rr if r["body_technical_valid"] is True]
        counts[mode]=dict(planned=len(rr),exact_empty_prefix=sum(r["exact_empty_prefix"] for r in rr),strict_valid=sum(r["strict_technical_valid"] is True for r in rr),body_valid=len(vv),body_exact=sum(r["body_semantic_exact"] is True for r in rr),body_xo_agree=sum(r["body_author_xo_agreement"] is True for r in rr),body_full_agree=sum(r["body_author_full_agreement"] is True for r in rr))
        if mode=="A_annotation":counts[mode]["per_flag_agreement"]={k:sum(r["flag_agreement"][k] for r in vv) for k in a.FLAGS}
    return dict(schema="v37_dev275_empty_envelope_diagnostic",partition="method-development/evaluation",strict_observation_sha256=PIN,scope="Retrospective diagnostic only. All strict original scores remain untouched. Remove only one exact leading empty think envelope, never nonempty reasoning, code fences or embedded JSON. Test body for diagnostic comparison, no scientific metric, no replayed model calls. Empty envelope is structurally compatible with pinned Qwen template conditional branch; cause attribution not independently verified.",prefix_repr=repr(PREFIX),rows=rows,counts=counts,actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False,external_source_dispatch=False)
if __name__=="__main__":
    d=build();OUT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(hashlib.sha256(OUT.read_bytes()).hexdigest(),d["counts"])
