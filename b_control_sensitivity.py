"""Per-control compatibility and spread: average calibration can hide instability."""
from fractions import Fraction as F
from pathlib import Path
import json,hashlib
from b_transfer_reference import FAMILIES,STEP

def controls(root,rows):
    p=FAMILIES[root]['prior']; v={r['arm']:F(r['value']) for r in rows if r['root']==root and r['arm'] in ('C1','C2','C3')}
    if set(v)!={'C1','C2','C3'}:raise ValueError('incomplete controls')
    detail={}
    for k,q in v.items():
        if q%STEP: compat=None
        else:
            index=int(q/STEP); lo=max(F(0),q-STEP/2); hi=min(F(1),q+STEP/2); compat=lo<p<hi or (index%2==0 and p in (lo,hi))
        detail[k]={'value':str(q),'error':str(q-p),'compatible_with_exact_prior_at_requested_grid':compat}
    vs=list(v.values()); return dict(controls=detail,mean_error=str(sum(vs)/3-p),spread=str(max(vs)-min(vs)),max_abs_error=str(max(abs(q-p) for q in vs)),all_controls_compatible=all(x['compatible_with_exact_prior_at_requested_grid'] is True for x in detail.values()),controls_independent=False)

def analyze(path):
    b=path.read_bytes(); d=json.loads(b); return dict(source_sha256=hashlib.sha256(b).hexdigest(),scope='descriptive_control_instability',runs={r['metadata']['model']:{root:controls(root,r['rows']) for root in FAMILIES} for r in d['runs']})
if __name__=='__main__':
    p=Path('evidence/v36_b_transfer_2026-12-22.json'); d=analyze(p); Path('evidence/v36_b_transfer_control_sensitivity_2026-12-22.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8'); print([(m,k,v['mean_error'],v['spread'],v['max_abs_error'],v['all_controls_compatible']) for m,rs in d['runs'].items() for k,v in rs.items()])
