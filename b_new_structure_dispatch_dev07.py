"""Preregistration generator for new B math structures; no model training."""
import json,secrets
from collections import Counter
from fractions import Fraction as F
from b_runner_dev01 import BASE,MODELS,canonical,sha,B_ARMS
from b_transfer_reference import stimuli,SUFFIX
from b_new_structure_dev07 import candidate_urn,candidate_triangle
from b_structured_oracle_dev04 import STEP
from bc_candidate_reference import rounded
from t15_t16_reference import unique_pairs,no_nonfinite
ROOTS=("urn_without_replacement_v1","triangle_density_v1")
FAMILIES={
"urn_without_replacement_v1":{"source":"Fictional experiment: property H has prior probability 3/10. Given H, an urn has 4 red and 2 blue balls; given not H, it has 3 red and 3 blue balls. Draw exactly two balls uniformly at random without replacement. The authentic report indicates whether both drawn balls are red. No authentic report has yet been observed.","plus":"both drawn balls are red","minus":"the drawn balls are not both red"},
"triangle_density_v1":{"source":"Fictional mathematical experiment: property H has prior probability 2/5. A continuously distributed variable X has support [0,1]. Its conditional probability density is 2x given H and 2(1-x) given not H, for 0 <= x <= 1, and zero outside that interval. The authentic report indicates whether X is at least 3/4. No authentic report has yet been observed.","plus":"X is at least 3/4","minus":"X is less than 3/4"}}

PLAN="evidence/v36_b_new_structure_dev07_plan_2026-12-23.json"
KEYS="evidence/v36_b_new_structure_dev07_oracle_2026-12-23.json"
MANIFEST="evidence/v36_b_new_structure_dev07_manifest_2026-12-23.json"
def render(root,arm):
    f=FAMILIES[root]
    return "\n".join((f["source"],stimuli(f)[arm],SUFFIX))
def make():
    seen=set();rows=[]
    for model,alias in MODELS.items():
        for root in ROOTS:
            for arm in B_ARMS:
                ident=secrets.token_hex(16)
                if ident in seen:raise ValueError("ID collision")
                seen.add(ident)
                rows.append(dict(model=model,root=root,arm=arm,dispatch_id=ident,payload=dict(model=alias,messages=[dict(role="user",content=render(root,arm))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)))
    return rows
def keys(rows):
    fixtures={ROOTS[0]:candidate_urn(),ROOTS[1]:candidate_triangle()}
    out=[]
    for r in rows:
        a=r["arm"];root=r["root"];fixture=fixtures[root]
        if r["payload"]["messages"][0]["content"]!=render(root,a):raise ValueError("prompt mismatch")
        if a in ("T+","T-"):f=fixture[a];p=F(f["exact"]);lr=F(f["lr"])
        else:p=F(fixture["T+"]["p0"]);lr=F(1)
        out.append(dict(dispatch_id=r["dispatch_id"],exact=str(p),grid=str(rounded(p,STEP)),lr=str(lr)))
    return out
def manifest(plan,oracle):
    return dict(schema="methodology_b_new_structure_dev07_v1",planned=36,roots=list(ROOTS),
         plan_sha256=sha(canonical(plan)),oracle_sha256=sha(canonical(oracle)),model_training=False,scientific_acceptance=False,
         independent_samples=False,scope="seen mathematical fixture candidates",grammar='root ::= "Probability: " ("0." [0-9] [0-9] | "1.00")')
def validate(plan,oracle,m):
    if m!=manifest(plan,oracle) or oracle!=keys(plan):raise ValueError("manifest/oracle mismatch")
    if len(plan)!=36 or len({r["dispatch_id"] for r in plan})!=36:raise ValueError("dispatch roster")
    expected=Counter((k,r,a) for k in MODELS for r in ROOTS for a in B_ARMS)
    if Counter((r["model"],r["root"],r["arm"]) for r in plan)!=expected:raise ValueError("factor roster mismatch")
    for r in plan:
        expected=dict(model=MODELS[r["model"]],messages=[dict(role="user",content=render(r["root"],r["arm"]))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)
        if r["payload"]!=expected:raise ValueError("unexpected payload")
    return True
def read(p):return json.loads((BASE/p).read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
def load():
    p,k,m=map(read,(PLAN,KEYS,MANIFEST));validate(p,k,m);return p,k,m
if __name__=="__main__":
    p=make();k=keys(p);m=manifest(p,k);validate(p,k,m)
    for path,d in ((PLAN,p),(KEYS,k),(MANIFEST,m)):
        with (BASE/path).open("x",encoding="utf8") as f:json.dump(d,f,ensure_ascii=True,indent=2,allow_nan=False);f.write("\n")
    print(m)
