"""Prospective paired diagnostic scorer. No missing-value substitution."""
from collections import Counter
from fractions import Fraction as F
from b_runner_dev01 import decode
from b_structured_oracle_dev04 import STEP

def observed_value(o):
    return decode(o['text']) if o and o.get('status')=='ok' else None

def measure(v,k):
    if v is None:
        return dict(numeric=False,grid=None,boundary=None,oracle_match=None,abs_grid=None,abs_exact=None)
    grid=v%STEP==0
    return dict(numeric=True,grid=grid,boundary=v in (0,1),oracle_match=v==F(k['grid']) if grid else None,
                abs_grid=str(abs(v-F(k['grid']))),abs_exact=str(abs(v-F(k['exact']))))

def compare(p,k,old,new):
    keys={r['dispatch_id']:r for r in k}
    if set(new)-set(keys):raise ValueError('unknown diagnostic observation')
    out={};rows=[]
    for r in p:
        i=r['dispatch_id'];b=r['baseline_dispatch_id'];j=(r['model'],r['condition'])
        counts=out.setdefault(j,Counter())
        key=keys[i]
        a=measure(observed_value(old.get(b)),key);z=measure(observed_value(new.get(i)),key)
        ag=a['abs_grid'];zg=z['abs_grid'];ae=a['abs_exact'];ze=z['abs_exact']
        delta=str(F(zg)-F(ag)) if ag is not None and zg is not None else None
        de=str(F(ze)-F(ae)) if ae is not None and ze is not None else None
        counts['planned']+=1
        counts['observed']+=i in new
        counts['transport_ok']+=bool(new.get(i) and new[i].get('status')=='ok')
        counts['numeric']+=z['numeric'];counts['grid_valid']+=z['grid'] is True
        counts['boundary']+=z['boundary'] is True;counts['oracle_match']+=z['oracle_match'] is True
        counts['paired_numeric']+=delta is not None
        counts['paired_grid_valid']+=a['grid'] is True and z['grid'] is True
        counts['grid_abs_improved']+=delta is not None and F(delta)<0
        counts['grid_abs_worsened']+=delta is not None and F(delta)>0
        counts['grid_abs_unchanged']+=delta is not None and F(delta)==0
        rows.append(dict(dispatch_id=i,baseline_dispatch_id=b,model=r['model'],condition=r['condition'],arm=r['arm'],seed=r['seed'],
                         baseline=a,probe=z,delta_abs_grid=delta,delta_abs_unrounded_exact=de))
    return dict(groups={':'.join(g):dict(c) for g,c in out.items()},rows=rows,
                science=False,paired_independent_samples=False,imputed=False)