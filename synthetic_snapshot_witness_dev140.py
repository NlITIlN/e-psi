"""Dev140 exact snapshot-union versus full-period union witness; preserve reviewer labels."""
import json,hashlib
from pathlib import Path
import synthetic_semantic_calibration_dev139 as p
R=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def worlds():
    # 3 observed times, each set contains exactly the records pending then.
    a=set(range(1,91));b=set(range(1,86));c=set(range(54,156))
    d=set(range(1,91));e=set(range(91,176));f=set(range(176,278))
    g=set(range(1,91));h=set(range(1,86));i=set(range(1,103))
    histories=[(g,h,i),(a,b,c),(d,e,f)]
    vals=[]
    for hist in histories:
        req(tuple(map(len,hist))==(90,85,102),'snapshot sizes')
        vals.append(len(set.union(*hist)))
    req(vals==[102,155,277],'union witnesses')
    # Distinct fixed observation sets, arbitrary number of additional unseen records in between.
    for extra in (0,1,1000,10000):
        transient=set(range(278,278+extra))
        req(not transient & set.union(d,e,f),'transient disjointness')
        req(len(set.union(d,e,f,transient))==277+extra,'full-period witness')
    return dict(observed_snapshots=[90,85,102],snapshot_union_bounds=[102,277],
        attainable_snapshot_unions=vals,period_union_lower=102,period_union_upper=None,
        period_union_size_with_1000_transients=1277,period_union_finite_upper_identified=False,
        overlap_forced=False,exactly_155_eligible=True,observed_sum_identifies_unique=False,
        proof='For any integer m>=0, take disjoint snapshot sets and m distinct transient records that appear and leave between observation instants. All snapshot counts unchanged; full-period union size 277+m. No finite data-derived upper bound without extra constraint.')
def report():
    packet=p.build();path=R/'evidence/v36_dev140_partial_reviewer_receipt.json';b=path.read_bytes();d=json.loads(b)
    req(d['prompt_sha256']==packet['prompt_sha256'],'prompt binding')
    req([x['name'] for x in d['reviewers']]==['Qwen4-Max','DeepSeek','Gemini Neon'],'reviewer roster')
    scores={}
    for x in d['reviewers']:
        if x['status']=='complete':
            req(set(x['labels'])==set(packet['key']),'reviewer ID roster')
            scores[x['name']]=sum(x['labels'][k]==v for k,v in packet['key'].items())
        else:req(x['labels'] is None,'unresolved reviewer labels')
    req(scores=={'Qwen4-Max':24,'DeepSeek':24},'observed label agreement')
    return dict(schema='v36_dev140_partial_review_and_snapshot_witness_v1',receipt_sha256=sha(b),prompt_sha256=d['prompt_sha256'],
                reviewer_label_agreement=scores,observed_judgments=48,planned_judgments=72,unresolved_reviewer='Gemini Neon',
                snapshot_witness=worlds(),reason_issue='Qwen x04 upper bound refers only to the union of observed snapshots, not the full-period union. s78 must not assert overlap is known.',
                label_changes=0,scientific_admission=False,independence_verified=False,human_reference=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),indent=2,sort_keys=True))
