"""Dev278: independent exact comparison of observed Dev277 reviewer final answers.
Only human-readable final answer normalization, not strict JSON response grading.
"""
from pathlib import Path
import hashlib, json
from fractions import Fraction as F
from itertools import product
from b_exact_oracle_dev270 import load_cases, rational_oracle, enumeration_oracle
BASE=Path(__file__).parent
PACKET=BASE/"evidence/v37_dev277_neutral_b_peer_review_packet.json"
OBS=BASE/"evidence/v37_dev278_neutral_b_reviewer_observations.json"
OUT=BASE/"evidence/v37_dev278_neutral_b_peer_review_receipt.json"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
    assert sha(PACKET)=="a4d39b52036e8e7fdc6c249111df2fface9d7c5a703226d9cf65a4d39395b5a6"
    packet=json.loads(PACKET.read_bytes())
    assert hashlib.sha256(packet["packet_text"].encode()).hexdigest()=="dfec435c34161a8fd5017e50e128630d682bc88a9c5a3cd3b9b0ba35a9230805"
    observations=json.loads(OBS.read_bytes())
    ids=packet["local_case_map"]
    assert ids==["B270-01","B270-04","B270-07","B270-10"]
    assert observations["packet_sha256"]==sha(PACKET)
    _, specs=load_cases()
    spec={r["id"]:r for r in specs}
    # Independent labeled enumeration on the packet itself.
    marked=[True]*9+[False]*14
    bag=[True]*7+[False]*4
    draws=list(product(bag,repeat=2))
    bounds=[F(6+sum(bits),29) for bits in product((0,1),repeat=8)]
    rounding=[n for n in range(751) if ((n+5)//10)*10==740]
    exact=[(F(sum(marked),len(marked)),),(F(sum(a and b for a,b in draws),len(draws)),),
           (min(bounds),max(bounds)),(F(min(rounding)),F(max(rounding)))]
    for case_id,e in zip(ids,exact):
        s=spec[case_id]
        assert e==rational_oracle(s["parameters"])==enumeration_oracle(s["parameters"])==tuple(map(F,s["author_expected"]))
    proposed=[(F(3,7),),(F(7,11),),(F(0),F(6)),(F(735),F(745))]
    verdicts=[p==e for p,e in zip(proposed,exact)]
    assert verdicts==[False]*4 and proposed[-1][0]==exact[-1][0]
    models=[]
    assert len(observations["reviews"])==3
    assert len(set(m["url"] for m in observations["reviews"]))==3
    for m in observations["reviews"]:
        assert [x["id"] for x in m["answers"]]==ids
        rows=[]
        for i,row in enumerate(m["answers"]):
            observed=tuple(map(F,row["exact"]))
            correct=observed==exact[i]
            rejects=row["proposed_correct"] is False
            assert correct and rejects
            rows.append(dict(id=ids[i],exact=[str(n) for n in exact[i]],observed=row["exact"],numeric_match=correct,proposed_rejected=rejects))
        models.append(dict(model=m["model"],url=m["url"],settings=m["settings"],cases=rows,correct_count=sum(r["numeric_match"] for r in rows)))
    return dict(schema="v37_dev278_neutral_b_peer_review_receipt",partition="method-development/evaluation",packet_sha256=sha(PACKET),observation_sha256=sha(OBS),oracle_cases=ids,independent_enumeration_sizes=[len(marked),len(draws),len(bounds),len(rounding)],models=models,
                correct_count=sum(m["correct_count"] for m in models),reviewed_count=12,all_proposed_wrong=True,
                caveat="Three auxiliary reviews on four exposed synthetic cases, not twelve independent observations and not a model ranking; reasoning origin cannot be identified from wrong value alone. Strict Dev274 ratings and diagnostic Dev275 untouched.",
                actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False)
if __name__=="__main__":
    d=verify()
    OUT.open("xb").write((json.dumps(d,indent=2,sort_keys=True)+"\n").encode())
    print(sha(OUT),d["correct_count"],"/",d["reviewed_count"])
