"""Finite precision-only contrast: the full frozen B45 8B query roster, no prompt variants."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
import b_report_identification_dev45_receipt as b45
import b_reproduction_dev50_receipt as b50
from run_b_reproduction_dev50_windows import ROOT,REPO,plan,command
from eval_exclusion_reference import digest
STEM='report_identification_dev45'
PATH=REPO/'evidence/v36_b_quantization_dev58_manifest.json'
OLD_SHA='20abfbd457b88b5ee5daaf33ebc6a4e44bd8ced6989f4ca765cbd436a628bcef'
Q4='a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b'
Q8='2f98cff159bcdf01431829406d43363ccacb76ed6b76d18bd9d6ab20976792c0'
Q8_BYTES=8709518656
Q8_FILENAME='Qwen3-8B-Q8_0.gguf'
REV='727d9924d050e83806b3471cf92c1cb11876a72a'
SOURCE='https://huggingface.co/ggml-org/Qwen3-8B-GGUF'
PRIMARY='b968826d9c46dd6066d109eabc6255188de91218'
def require(v,msg):
    if not v:raise ValueError(msg)
def normalized(c):return [a.replace(str(ROOT),'<workspace>') for a in c]
def load_rows():
    m,kind,rows=plan(STEM,'8b')  # exact frozen B45 original payload; no key opened
    require(len(rows)==12 and len({x['dispatch_id'] for x in rows})==12,'roster')
    args=command(m,'8b');q8=args.copy();q8[q8.index('-m')+1]=str(ROOT/Q8_FILENAME)
    require(sum(x!=y for x,y in zip(args,q8))==1,'one command factor')
    return m,kind,rows,args,q8

def build():
    require(sha(b50.PATH.read_bytes())==OLD_SHA,'B50 receipt pin')
    old=b45.replay(b45.read(b45.PATH));base=next(x for x in old['runs'] if x['metadata']['model']=='8b')
    rr=b50.read(b50.PATH);summary=b50.replay(rr);stats=summary['groups'][STEM+':8b']
    require(stats['planned']==stats['qualified']==stats['raw_equal']==stats['strict_equal']==12,'same host repeat binding')
    m,kind,rows,args,q8=load_rows();require(base['metadata']['command']==normalized(args) and base['metadata']['model_sha256']==Q4,'Q4 original command')
    require(len(base['rows'])==12 and all(a['dispatch_id']==b['dispatch_id'] and a['request']==b['payload'] and a['parsed']['status']=='ok' for a,b in zip(base['rows'],rows)),'baseline receipt binding')
    return dict(schema='v36_b58_quantization_contrast_v1',scope='same upstream repository revision, same host, Q4 vs Q8 file only; one linked fictional family, no scientific admission',model_source=SOURCE,source_revision=REV,primary_source_revision=PRIMARY,q4_sha256=Q4,q8_sha256=Q8,q8_bytes=Q8_BYTES,q8_file=Q8_FILENAME,baseline_receipt_sha256=sha(b45.PATH.read_bytes()),baseline_plan_sha256=sha(b45.PLAN.read_bytes()),baseline_key_sha256=sha(b45.KEY.read_bytes()),b50_receipt_sha256=OLD_SHA,projected_roster_sha256=sha(canonical(rows)),dispatch_ids=[r['dispatch_id'] for r in rows],planned=12,grammar=m.GRAMMAR,q4_command=normalized(args),q8_command=normalized(q8),runtime=rr['preflight']['runtime'],binary_sha256=rr['preflight']['binary_sha256'],runtime_dlls=rr['preflight']['runtime_dlls'],memory_preflight_gib='10.5',memory_cutoff_gib='1.5',stable_baseline=True,scientific_acceptance=False,model_training=False,independence_claimed=False)
if __name__=='__main__':
    b=canonical(build());PATH.open('xb').write(b);print(sha(b))
