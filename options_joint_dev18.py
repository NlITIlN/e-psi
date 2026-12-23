"""Dev18: exact finite joint set for category exposure, empty fraction and composition."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from options_window_dev16 import observed_counts,options,analytical,verify as parent_verify,PIN as PARENT_PIN
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_options_joint_dev18_2026-12-23.json'

def vectors(k,u):
    if type(k) is not int or k<1 or type(u) is not int or u<0:raise ValueError('roster')
    return {(t,d) for t in range(u+1) for d in product(range(t+1),repeat=k) if sum(d)>=t}

def witness(k,u,t,d):
    if type(k) is not int or k<1 or type(u) is not int or u<0 or type(t) is not int or not 0<=t<=u or len(d)!=k or any(type(x) is not int or not 0<=x<=t for x in d) or sum(d)<t:raise ValueError('unattainable increments')
    rows=[set() for _ in range(u)];idx=0
    # Each category occupies <=t consecutive circular rows, so no duplicate
    # category in any row. At least t assignments cover every active row.
    for i,c in enumerate(d):
        for j in range(c):rows[(idx+j)%t].add(i)
        idx+=c
    if sum(bool(r) for r in rows)!=t or tuple(sum(i in r for r in rows) for i in range(k))!=tuple(d):raise ArithmeticError('construction')
    return tuple(map(frozenset,rows))

def direct_vectors(k,u):
    return {(sum(bool(r) for r in rows),tuple(sum(i in r for r in rows) for i in range(k))) for rows in product(options(k),repeat=u)}

def joint(rows,k):
    n,u,o,m,e=observed_counts(rows,k);out=set()
    for t,d in vectors(k,u):
        a=tuple(x+y for x,y in zip(m,d));M=sum(a)
        out.add((tuple(F(x,n) for x in a),F(e+u-t,n),tuple(F(x,M) for x in a) if M else None))
    return out

def direct_joint(rows,k):
    n,u,o,m,e=observed_counts(rows,k);out=set()
    for new in product(options(k),repeat=u):
        it=iter(new);full=[next(it) if r is None else r for r in rows];a=tuple(sum(i in r for r in full) for i in range(k));M=sum(a)
        out.add((tuple(F(x,n) for x in a),F(sum(not r for r in full),n),tuple(F(x,M) for x in a) if M else None))
    return out

def build():
    parent_verify();total=0;direct_count=0;fixtures=0
    for k in range(1,5):
        for u in range(4):
            v=vectors(k,u)
            if v!=direct_vectors(k,u):raise ArithmeticError('vector exhaustion')
            for t,d in v:witness(k,u,t,d)
            total+=len(v);direct_count+=(2**k)**u;fixtures+=1
    examples={
        'one_missing_two_categories':[frozenset({0}),None],
        'empty_and_two_missing':[frozenset(),None,None],
        'mixed_three_categories':[frozenset({0,2}),frozenset({1}),frozenset(),None,None],
    }
    result={}
    for name,r in examples.items():
        k=3 if 'three' in name else 2;j=joint(r,k)
        if j!=direct_joint(r,k):raise ArithmeticError('joint projection')
        a=analytical(r,k);exp=[(min(q[0][i] for q in j),max(q[0][i] for q in j)) for i in range(k)];empty=(min(q[1] for q in j),max(q[1] for q in j));share=[(min(q[2][i] for q in j if q[2] is not None),max(q[2][i] for q in j if q[2] is not None)) for i in range(k)]
        if (exp,empty,share)!=(a['exposure_bounds'],a['empty_rate_bounds'],a['conditional_incidence_bounds']):raise ArithmeticError('marginal projection')
        result[name]=dict(points=len(j),undefined=sum(q[2] is None for q in j),max_first_exposure_and_max_empty_possible=any(q[0][0]==exp[0][1] and q[1]==empty[1] for q in j),all_points=sorted([[[str(x) for x in q[0]],str(q[1]),[str(x) for x in q[2]] if q[2] is not None else []] for q in j]))
    return dict(schema='methodology_options_joint_dev18_v1',parent_pin=PARENT_PIN,condition='0<=t<=u; 0<=d_i<=t integers; sum d_i>=t; t nonempty unknown rows',proof='cyclic placement of each category in at most t distinct successive rows, total >=t visits covers all t; remaining u-t rows empty',vector_fixtures=fixtures,verified_vectors=total,enumerated_assignments=direct_count,examples=result,counts_not_probabilities=True,conditional_independence_not_assumed=True,scientific_acceptance=False,model_training=False,new_model_calls=0)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['verified_vectors'],d['enumerated_assignments'],[(k,v['points']) for k,v in d['examples'].items()])
