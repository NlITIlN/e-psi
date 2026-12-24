"""Dev270: frozen exact synthetic B diagnostic, independent finite and rational oracles."""
import hashlib,json,re
from fractions import Fraction as F
from itertools import product, permutations
from math import ceil
from pathlib import Path
BASE=Path(__file__).resolve().parent
PINS={
"evidence/v37_dev269_split_a_b_development_plan.json":"53863cdb31ae064060ea97236c1bd59102f350179614827162a1b6d3fe3fbb63",
"evidence/v37_dev270_b_synthetic_input_cases.json":"3b39de7d15cc54a3aec6ac24092fa3510a3707fdaca6d03167d1b6944b32de6d",
"evidence/v37_dev270_b_reference_spec.json":"a18e5c54a4667aec584b7457b1f47a7fd5b30005c1fea47be9d6a2af3854e5ee",
}
RECEIPT=BASE/"evidence/v37_dev270_b_exact_oracle_receipt.json"
def require(b,msg):
    if not b:raise ValueError(msg)
def get(n):
    p=BASE/n;require(hashlib.sha256(p.read_bytes()).hexdigest()==PINS[n],"input drift: "+n)
    return json.loads(p.read_bytes())
def valid_int(n):return type(n) is int and n>=0
def validate(p):
    require(type(p) is dict,"parameters")
    k=p.get("kind")
    if k=="conditional":
        require(set(p)=={"kind","cells","condition","target"},"conditional keys")
        require(type(p["cells"]) is list and len(p["cells"])==4 and all(valid_int(n) for n in p["cells"]),"cells")
        require(p["condition"] in ("marked","first_group","second_group") and p["target"] in ("orange","marked"),"condition/target")
    elif k=="draw":
        require(set(p)=={"kind","total","marked","replacement"} and valid_int(p["total"]) and valid_int(p["marked"]) and type(p["replacement"]) is bool,"draw")
        require(0<=p["marked"]<=p["total"] and p["total"]>=1+(not p["replacement"]),"draw population")
    elif k=="union":
        require(set(p)=={"kind","a","b"},"union keys")
        for a in (p["a"],p["b"]):require(type(a) is list and len(a)==2 and all(valid_int(v) for v in a) and 0<=a[0]<=a[1] and a[1]>0,"probability")
    elif k=="missing":
        require(set(p)=={"kind","positive","negative","unknown"} and all(valid_int(p[n]) for n in ("positive","negative","unknown")),"missing counts")
        require(sum(p[n] for n in ("positive","negative","unknown"))>0,"empty denominator")
    elif k=="rounding":
        require(set(p)=={"kind","display","step"} and valid_int(p["display"]) and valid_int(p["step"]) and p["step"]>0 and p["display"]%p["step"]==0,"rounding")
    else:raise ValueError("unknown kind")
def rational_oracle(p):
    validate(p);k=p["kind"]
    if k=="conditional":
        a,b,c,d=p["cells"]
        # Four disjoint cell counts, closed-form intersections and denominators.
        denom={"marked":a+c,"first_group":a+b,"second_group":c+d}[p["condition"]]
        num={("marked","orange"):a,("marked","marked"):a+c,
             ("first_group","orange"):a+b,("first_group","marked"):a,
             ("second_group","orange"):0,("second_group","marked"):c}[p["condition"],p["target"]]
        require(denom>0,"empty condition")
        return (F(num,denom),)
    if k=="draw":
        n,m=p["total"],p["marked"]
        return ((F(m,n)**2 if p["replacement"] else F(m*(m-1),n*(n-1))),)
    if k=="union":
        a,b=F(*p["a"]),F(*p["b"])
        return (a+b-a*b,)
    if k=="missing":
        x,y,u=p["positive"],p["negative"],p["unknown"];n=x+y+u
        return (F(x,n),F(x+u,n))
    # Half-up maps real values in [display-step/2, display+step/2).
    v,q=p["display"],p["step"]
    return (F(max(0,ceil(F(2*v-q,2)))),F(ceil(F(2*v+q,2))-1))
def enumeration_oracle(p):
    validate(p);k=p["kind"]
    if k=="conditional":
        # Explicit finite labeled tokens. Select conditional space, then count target.
        pop=[(g,m) for n,(g,m) in zip(p["cells"],[(0,True),(0,False),(1,True),(1,False)]) for _ in range(n)]
        cond={"marked":lambda t:t[1],"first_group":lambda t:t[0]==0,"second_group":lambda t:t[0]==1}[p["condition"]]
        target=(lambda t:t[0]==0) if p["target"]=="orange" else (lambda t:t[1])
        selected=[t for t in pop if cond(t)]
        require(len(selected)>0,"empty condition")
        return (F(sum(target(t) for t in selected),len(selected)),)
    if k=="draw":
        pop=list(range(p["total"]));marked=set(pop[:p["marked"]])
        pairs=list(product(pop,pop)) if p["replacement"] else list(permutations(pop,2))
        return (F(sum(i in marked and j in marked for i,j in pairs),len(pairs)),)
    if k=="union":
        aa,an=p["a"];ba,bn=p["b"]
        pairs=list(product(range(an),range(bn)))
        return (F(sum(i<aa or j<ba for i,j in pairs),len(pairs)),)
    if k=="missing":
        # enumerate all labeled binary completions; no imputation.
        x,y,u=p["positive"],p["negative"],p["unknown"];n=x+y+u
        require(u<=16,"bounded enumeration")
        vals=[F(x+sum(bits),n) for bits in product((0,1),repeat=u)]
        return (min(vals),max(vals))
    v,q=p["display"],p["step"]
    require(v+q<=1000000,"bounded rounding enumeration")
    candidates=[]
    for n in range(v+q+1):
        a,b=divmod(n,q)
        displayed=(a+(2*b>=q))*q
        if displayed==v:candidates.append(n)
    require(bool(candidates),"no integers")
    return (F(min(candidates)),F(max(candidates)))
def canonical(values):return [str(x) for x in values]
def load_cases():
    ins=get("evidence/v37_dev270_b_synthetic_input_cases.json")
    spec=get("evidence/v37_dev270_b_reference_spec.json")
    plan=get("evidence/v37_dev269_split_a_b_development_plan.json")
    require(ins["plan_sha256"]==PINS["evidence/v37_dev269_split_a_b_development_plan.json"],"plan reference")
    require(plan["scientific_gates"]["actual_n"]==0 and spec["actual_scientific_n"]==0 and not spec["model_training"],"scope")
    require([x["id"] for x in ins["cases"]]==[x["id"] for x in spec["cases"]]==[f"B270-{i:02}" for i in range(1,13)],"case order")
    require(len({x["prompt"] for x in ins["cases"]})==12,"duplicate prompt")
    require(all(i["response_kind"]==r["response_kind"] for i,r in zip(ins["cases"],spec["cases"])),"format mismatch")
    return ins["cases"],spec["cases"]
def build():
    ins,spec=load_cases();out=[]
    for i,r in zip(ins,spec):
        a,b=rational_oracle(r["parameters"]),enumeration_oracle(r["parameters"])
        expected=tuple(F(v) for v in r["author_expected"])
        require(a==b==expected,"oracle mismatch: "+r["id"])
        require(len(a)==(1 if r["response_kind"]=="scalar" else 2),"arity")
        out.append(dict(id=r["id"],response_kind=r["response_kind"],author_expected=canonical(expected),rational=canonical(a),enumeration=canonical(b),prompt_sha256=hashlib.sha256(i["prompt"].encode()).hexdigest()))
    return dict(schema="v37_dev270_b_exact_oracle_receipt",partition="method-development/evaluation",pins=PINS,oracle_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),cases=out,count=len(out),all_equal=True,actual_scientific_n=0,admitted=False,model_training=False,model_calls=0)
NUM=re.compile(r"^[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?$")
def no_dupes(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"duplicate key")
        out[k]=v
    return out
def invalid_constant(x):raise ValueError("nonfinite JSON")
def parse_number(s):
    require(type(s) is str and len(s)<=128 and NUM.fullmatch(s),"not exact rational string")
    return F(s)
def evaluate(response,kind,expected):
    require(kind in ("scalar","range"),"response kind")
    require(len(expected)==(1 if kind=="scalar" else 2),"reference arity")
    if response is None:return dict(received=False,technical_valid=False,semantic_exact=None,observed=None,reason="missing")
    try:
        require(type(response) is str and len(response)<=2048,"invalid payload")
        d=json.loads(response,object_pairs_hook=no_dupes,parse_constant=invalid_constant)
        keys=("value",) if kind=="scalar" else ("min","max")
        require(type(d) is dict and set(d)==set(keys),"wrong keys or structure")
        vals=tuple(parse_number(d[k]) for k in keys)
    except (ValueError,TypeError,ZeroDivisionError,RecursionError) as e:
        return dict(received=True,technical_valid=False,semantic_exact=None,observed=None,reason="invalid_format")
    return dict(received=True,technical_valid=True,semantic_exact=vals==tuple(expected),observed=canonical(vals),reason="exact" if vals==tuple(expected) else "wrong_value")
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(hashlib.sha256(RECEIPT.read_bytes()).hexdigest(),d["count"],"all equal",d["all_equal"])
