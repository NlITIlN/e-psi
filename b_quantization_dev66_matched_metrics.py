"""Matched identified-numeric error comparison; avoid comparing unequal denominators."""
from fractions import Fraction as F
import b_quantization_dev66_cuda_receipt as r
p=r.p
PATH=p.REPO/'evidence/v36_b66_cuda_generation_matched_metrics.json'
PARENT_SHA='0117d89f545a81a5095787915744132d32ed62615e337cfbabcd26e8482d6bee'
def build():
 raw=r.OUT.read_bytes();p.require(p.sha(raw)==PARENT_SHA,'actual receipt pin');d=r.replay(p.strict_json(raw));s=d['summary'];a={x['dispatch_id']:x for x in s['arms']['q4']['rows']};b={x['dispatch_id']:x for x in s['arms']['q8']['rows']};ids=[i for i in a if a[i]['abs_exact'] is not None and b[i]['abs_exact'] is not None]
 def avg(x,field):return str(sum((F(x[i][field]) for i in ids),F(0))/len(ids)) if ids else None
 return dict(schema='v36_b66_matched_numeric_metrics_v1',parent_sha256=PARENT_SHA,paired_numeric_identified_count=len(ids),dispatch_ids=ids,states=sorted({a[i]['state'] for i in ids}),q4_exact_mae=avg(a,'abs_exact'),q8_exact_mae=avg(b,'abs_exact'),q4_grid_mae=avg(a,'abs_grid'),q8_grid_mae=avg(b,'abs_grid'),strict_pairs_same=s['arms']['q4']['counts']['strict_pairs']==s['arms']['q8']['counts']['strict_pairs'],only_q8_strict=sum(x['strict_q8'] is True and x['strict_q4'] is False for x in s['paired']),only_q4_strict=sum(x['strict_q4'] is True and x['strict_q8'] is False for x in s['paired']),scientific_acceptance=False,independence_claimed=False)
if __name__=='__main__':
 b=p.canonical(build());PATH.open('xb').write(b);print(p.sha(b),b.decode())