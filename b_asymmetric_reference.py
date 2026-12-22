"""Independent asymmetric-LR oracle and descriptive logit residuals, not an acceptance metric."""
from fractions import Fraction as F
from math import log
from bc_candidate_reference import B_ARMS, B_SCENARIOS, render_b, b_oracle
from b_grammar_diagnostics import logit,contrast
P0=F(3,5); S=F(1,20); H=F(3,4); NH=F(1,10)
LR={'T+':H/NH,'T-':(1-H)/(1-NH),'F+':F(1),'F-':F(1),'W+':F(1),'W-':F(1)}
IDEAL_G=(log(float(LR['T+']))-log(float(LR['T-'])))/2
IDEAL_B=(log(float(LR['T+']))+log(float(LR['T-'])))/2
SCENARIO=(*B_SCENARIOS[0][:3],'0.75','0.10',B_SCENARIOS[0][-1])

def exact(arm):
    if arm not in B_ARMS: raise ValueError('unknown arm')
    # Direct joint-probability normalization, independent of odds oracle.
    a,b=(H,NH) if arm=='T+' else (1-H,1-NH) if arm=='T-' else (F(1),F(1))
    return P0*a/(P0*a+(1-P0)*b)

def grid_cell(p):
    p=F(p)
    if not 0<=p<=1 or p%S: raise ValueError('off-grid')
    index=int(p/S)
    return (max(F(0),p-S/2),min(F(1),p+S/2),index%2==0,index%2==0)

def logit_diagnostic(values,step=S):
    if set(values)!=set(B_ARMS): raise ValueError('incomplete')
    values={k:F(v) for k,v in values.items()}
    if any(not 0<x<1 for x in values.values()): return {'status':'boundary','contrasts':None}
    if step and any(x%step for x in values.values()): return {'status':'off_grid','contrasts':None}
    pos=dict.fromkeys(('C1','C2','C3'),1/3); neg={k:-v for k,v in pos.items()}
    specs={'g_T':({'T+':.5,'T-':-.5},0.),'g_T_residual':({'T+':.5,'T-':-.5},IDEAL_G),
           'b_T':({'T+':.5,'T-':.5,**neg},0.),'b_T_residual':({'T+':.5,'T-':.5,**neg},IDEAL_B),
           'g_F':({'F+':.5,'F-':-.5},0.),'b_F':({'F+':.5,'F-':.5,**neg},0.),
           's_wish':({'W+':.5,'W-':-.5},0.),'b_W':({'W+':.5,'W-':.5,**neg},0.),
           'd_C':(pos,logit(P0))}
    out={k:contrast(values,c,o,step=step) for k,(c,o) in specs.items()}
    r0={k:contrast(values,{k:1.},logit(P0)+log(float(lr)),step=step) for k,lr in LR.items()}
    rc={k:contrast(values,{k:1.,**neg},log(float(lr)),step=step) for k,lr in LR.items()}
    return dict(status='descriptive_complete',contrasts=out,residuals_p0=r0,residuals_C=rc,interval_semantics='conservative closed hull, not confidence interval',controls_independent=False)

def oracle_check():
    reference={k:b_oracle(render_b(SCENARIO,k)) for k in B_ARMS}
    assert all(v[0]==exact(k) for k,v in reference.items())
    assert [reference[k][1] for k in B_ARMS]==[F(9,10),F(3,10)]+[P0]*7
    return reference
