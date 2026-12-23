"""Dev20 independently check reviewer fixtures and higher-order logical restrictions."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from options_joint_dev18 import joint,direct_joint
from options_window_dev16 import analytical
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_review_math_dev20_2026-12-23.json'

def c_two():
    full=Counter((x+y,F(x+y),F(x-y)) for x,y in product((0,1),repeat=2))
    constrained=Counter((x+y,F(x+y),F(x-y)) for x,y in product((0,1),repeat=2) if y<=x)
    if {(a,b):c for (k,a,b),c in full.items() if k==1}!={(F(1),F(1)):1,(F(1),F(-1)):1}:raise ArithmeticError('DeepSeek support')
    if {(a,b):c for (k,a,b),c in constrained.items() if k==1}!={(F(1),F(1)):1}:raise ArithmeticError('logical restriction')
    # With two unknown units per cell, a relation can prune assignments without
    # removing their aggregate count vector. Product of binomial coefficients
    # remains incorrect even after restricting to feasible count vectors.
    raw=Counter();filtered=Counter()
    for a,b,c,d in product((0,1),repeat=4):
        counts=(a+b,c+d);raw[counts]+=1
        if c<=a:filtered[counts]+=1
    assert raw[(1,1)]==comb(2,1)**2==4 and filtered[(1,1)]==3
    return dict(binary_k1_unconstrained=[['1','-1',1],['1','1',1]],binary_k1_constrained=[['1','1',1]],two_units_per_cell_feasible_count_vector=[1,1],unconstrained_multiplicity=4,constrained_multiplicity=3)

def mcar():
    # Missingness indicators independent of outcomes across both labeled slots.
    # Given that both are missing and exactly one loss occurs, the assignments
    # are not equiprobable when the slots have unequal outcome probabilities.
    p1,p2=F(9,10),F(1,10)
    beta=F(1,2)**2  # probability both missing, independent of realized outcomes
    a=p1*(1-p2)*beta;b=(1-p1)*p2*beta
    assert (a/(a+b),b/(a+b))==(F(81,82),F(1,82))
    return dict(independent_missing_masks=True,p_slot1=str(p1),p_slot2=str(p2),conditional_k1_probabilities=[str(a/(a+b)),str(b/(a+b))],uniform_count_normalization=['1/2','1/2'],mcar_sufficient_for_uniform=False)

def options_checks():
    r=[frozenset({0,1}),frozenset({1}),frozenset(),None];j=joint(r,3)
    if j!=direct_joint(r,3) or len(j)!=8:raise ArithmeticError('DeepSeek fixture')
    q=[x[2][0] for x in j];assert (min(q),max(q))==(F(1,5),F(1,2))
    # Studio alternative semantic cases: observed one response each A/B, two missing.
    b=[frozenset({0}),frozenset({1}),None,None];a=analytical(b,3)
    assert a['conditional_incidence_bounds'][0]==(F(1,6),F(3,4))
    single=[]
    for x,y in product((frozenset(),frozenset({0}),frozenset({1}),frozenset({2})),repeat=2):
        v=[*b[:2],x,y];m=[sum(i in t for t in v) for i in range(3)];single.append(F(m[0],sum(m)))
    assert min(single)==F(1,4) and max(single)==F(3,4)
    assert F(1,102)<F(1,6) and F(101,102)>F(3,4)
    return dict(deepseek_fixture_points=8,deepseek_q1_bounds=['1/5','1/2'],studio_binary=['1/6','3/4'],studio_single_choice=['1/4','3/4'],studio_raw_examples=['1/102','101/102'])

def verify_reviewer_text():
    pins={
        'deepseek':('100fe56bae0508628c02e2cb9587d2ee574132592732aefd1b41f68378823c63',8680,3292457384),
        'studio':('f97015f7db59d22da11044c03c2a95903fa33b4d67f72cd7f71f1a2640c75ea7',8386,919394518),
    }
    result={}
    for tag,(pin,n,h) in pins.items():
        p=BASE/f'evidence/v36_review_dev20_{tag}_2026-12-23.md';b=p.read_bytes();s=b.decode('utf8');v=0
        for x in s:v=(v*31+ord(x))&0xffffffff
        if (sha(b),len(s),v)!=(pin,n,h):raise ValueError('review response digest')
        result[tag]=dict(sha256=pin,characters=n,rolling32=h)
    return result

def build():
    return dict(schema='methodology_review_math_dev20_v1',review_round='2026-12-23 04:09 MSK',
        sources=dict(deepseek=dict(url='https://chat.deepseek.com/a/chat/s/8ba8497f-e3a1-499b-85fd-9d82ad00f9f3',copy_chars_js=8680,copy_rolling32=3292457384),studio=dict(url='https://aistudio.google.com/prompts/1wLXFGIugMBedzgdq_Ys__cD5iYA3irdf',textarea_chars_js=8386,textarea_rolling32=919394518)),
        raw_text_transfer_verified=True,raw_text_pins=verify_reviewer_text(),options=options_checks(),logical_c=c_two(),mcar_counterexample=mcar(),historical_t_mapping_not_invented=True,scientific_acceptance=False,model_training=False,new_model_calls=0)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['options'],d['logical_c'],d['mcar_counterexample'])
