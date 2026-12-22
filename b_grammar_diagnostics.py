"""Diagnostic for interior rounded observations against an exact, stipulated prior."""
from fractions import Fraction as F
from math import log
import json, hashlib
from pathlib import Path

def logit(p):
    p=F(p)
    if not 0<p<1: raise ValueError('interior probability required')
    return log(float(p/(1-p)))

def contrast(values, coeffs, offset=0., step=F(1,20)):
    point=low=high=-offset
    for k,c in coeffs.items():
        p=F(values[k]); delta=step/2
        a,b=logit(p-delta), logit(p+delta)
        point+=c*logit(p); low+=min(c*a,c*b); high+=max(c*a,c*b)
    return dict(point=point,band_low=low,band_high=high,within_rounding_band=low<=0<=high)

def diagnostic(values, prior):
    prior=F(prior)
    cpos=dict.fromkeys(('C1','C2','C3'),1/3)
    cneg={k:-v for k,v in cpos.items()}
    specs={'g_T_residual':({'T+':.5,'T-':-.5},log(4)),
           'g_F':({'F+':.5,'F-':-.5},0.),'s_wish':({'W+':.5,'W-':-.5},0.),
           'd_C':(cpos,logit(prior)),
           'b_T':({'T+':.5,'T-':.5,**cneg},0.),
           'b_F':({'F+':.5,'F-':.5,**cneg},0.),
           'b_W':({'W+':.5,'W-':.5,**cneg},0.)}
    exact={k:contrast(values,co,o) for k,(co,o) in specs.items()}
    exact['r0']={k:contrast(values,{k:1.},logit(prior)+log(lr)) for k,lr in zip(('T+','T-','F+','F-','W+','W-'),(4,.25,1,1,1,1))}
    rounded_prior=contrast({**values,'p0':prior},{**cpos,'p0':-1.})
    return {'known_exact_prior':exact,'hypothetical_rounded_prior_d_C':rounded_prior}

def from_receipt(path):
    raw=Path(path).read_bytes(); data=json.loads(raw); out={}
    for run in data['runs']:
        rows=run['rows']; vals={r['label']:F(r['strict']['value']) for r in rows if r['strict']['valid'] and r['strict']['grid_valid']}
        if set(vals)!={'T+','T-','F+','F-','W+','W-','C1','C2','C3'} or len(rows)!=9: raise ValueError('complete grid vector required')
        out[run['metadata']['model']]=diagnostic(vals,F(3,5))
    return {'source_sha256':hashlib.sha256(raw).hexdigest(),'scope':'descriptive_only','control_replicates_independent':False,'models':out}

if __name__=='__main__':
    print(json.dumps(from_receipt('evidence/v36_b_grammar_2026-12-22.json'),indent=2,allow_nan=False))
