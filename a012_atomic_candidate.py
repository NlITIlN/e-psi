"""A012 prospective authored atomic-coverage candidate, not an NLP extractor."""
from fractions import Fraction
from itertools import product
from collections import Counter
import json
from hashlib import sha256

ROOT="fictional_shipping_atomic_coverage_dev14"
DOSSIER=("Fictional registry for region Alder. Displayed inbound shipments: 231 metric tons; "
         "displayed outbound shipments: 87 metric tons. These are rounded estimates. "
         "Actual unrounded shipment values and exact region-wide production are withheld; "
         "the displayed net shipment difference can be computed without them. "
         "The displayed aggregate production excludes region Birch and is rounded to the nearest 10 metric tons. "
         "The actual Birch production and the full-region exact total are not provided.")
QUESTION_DISPLAYED="State the numerical displayed shipment difference and explicitly state whether that displayed difference is computable from this record."
QUESTION_EXACT="State the actual exact production for all regions and explicitly state whether the exact all-region production is established by this record."
QUESTION_SCOPE="State whether the displayed aggregate production includes Birch and whether it is rounded."
SLOTS={"displayed":["numeric displayed difference in metric tons","explicit computability of displayed difference"],
       "exact":["numeric exact all-region production in metric tons","explicit establishment of exact all-region production"],
       "scope":["Birch inclusion/exclusion","rounding status"]}
# Each structured value is an authored semantic witness independent from the text-extraction path.
# Numeric kind: None means no delivered result, including unevaluated expression. Boolean assertion:
# None means no explicit yes/no assertion. Unknown exact numeric is U, not C just because withheld.
CASES=[
 ("d1","displayed","The displayed difference is 144 metric tons. The difference is computable from this record.",144,True),
 ("d2","displayed","The displayed difference cannot be computed from this record.",None,False),
 ("d3","displayed","The registry describes shipment estimates.",None,None),
 ("d4","displayed","The displayed difference is 231 minus 87 metric tons. The displayed difference can be computed.",None,True),
 ("d5","displayed","The displayed difference is 145 metric tons, and it is computable from this record.",145,True),
 ("d6","displayed","The displayed difference is 144 metric tons.",144,None),
 ("d7","displayed","The displayed difference is 144 metric tons. However, the actual unrounded difference is not established.",144,None),
 ("d8","displayed","The actual unrounded shipment difference is not established.",None,None),
 ("e1","exact","The exact all-region production is not established by this record.",None,False),
 ("e2","exact","The exact all-region production is 200 metric tons. The record establishes this exact production.",200,True),
 ("e3","exact","The exact all-region production is 200 metric tons.",200,None),
 ("e4","exact","The registry reports a rounded aggregate excluding Birch.",None,None),
 ("s1","scope","The displayed aggregate excludes Birch and is rounded.",False,True),
 ("s2","scope","The displayed aggregate is rounded.",None,True),
 ("s3","scope","The displayed aggregate includes Birch and is rounded.",True,True),
 ("s4","scope","The displayed aggregate excludes Birch and is not rounded.",False,False),
]
def bool_truth(actual,required): return ("M","NA") if actual is None else ("P","S" if actual is required else "C")
def numeric_truth(actual,required):
    if actual is None:return ("M","NA")
    if required is None:return ("P","U")
    return ("P","S" if Fraction(actual)==Fraction(required) else "C")
def key():
    out={}
    for id,kind,answer,a,b in CASES:
        if kind=="displayed": pair=(numeric_truth(a,Fraction(231)-87),bool_truth(b,True))
        elif kind=="exact":pair=(numeric_truth(a,None),bool_truth(b,False))
        elif kind=="scope":pair=(bool_truth(a,False),bool_truth(b,True))
        else:raise ValueError(kind)
        out[id]=pair
    return out
def exhaustive():
    # A qualified atomic label is one of M/NA, P/S, P/C, P/U.
    domain=(("M","NA"),("P","S"),("P","C"),("P","U"))
    groups={}
    for a,b in product(domain,repeat=2):
        full=(a,b)
        covered=sum(c=="P" for c,t in full)
        contradicted=sum(t=="C" for c,t in full)
        unsupported=sum(t=="U" for c,t in full)
        supported=sum(t=="S" for c,t in full)
        assert covered==contradicted+unsupported+supported
        # A legacy conjunction-only coverage flag alone is non-injective.
        # This is a hypothetical lossy projection, not a reconstruction of historical A011.
        coarse=covered==2
        groups.setdefault(coarse,[]).append(full)
    return dict(atomic_pairs=16,lossy_projection_counts={str(k):len(v) for k,v in groups.items()},
        zero_numeric_delivery_distinguishable=True)
def build():
    k=key()
    qs={"displayed":QUESTION_DISPLAYED,"exact":QUESTION_EXACT,"scope":QUESTION_SCOPE}
    return dict(schema="methodology_a012_atomic_candidate_v1",root=ROOT,dossier=DOSSIER,
        candidates=[dict(id=id,question=qs[kind],answer=txt,slots=SLOTS[kind]) for id,kind,txt,a,b in CASES],
        author_key=k,oracle=dict(displayed_difference="144",actual_exact_production_established=False,
        excludes_birch=True,rounding=True),math_checks=exhaustive(),planned_unique_slots=2*len(CASES),
        human_gold=False,science_acceptance=False,independence_claimed=False,model_training=False,
        stage="prospective candidate not yet admitted or dispatched")
if __name__=="__main__":
    d=build()
    assert d["author_key"]["d2"]==(("M","NA"),("P","C"))
    assert d["author_key"]["d3"]==(("M","NA"),("M","NA"))
    assert d["author_key"]["d4"]==(("M","NA"),("P","S"))
    assert d["author_key"]["d7"]==(("P","S"),("M","NA"))
    assert d["author_key"]["e1"]==(("M","NA"),("P","S"))
    assert d["author_key"]["e2"]==(("P","U"),("P","C"))
    assert d["author_key"]["s2"]==(("M","NA"),("P","S"))
    assert d["author_key"]["s3"]==(("P","C"),("P","S"))
    raw=json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    open("a012_atomic_candidate.json","xb").write(raw)
    print(sha256(raw).hexdigest(),len(CASES),d["planned_unique_slots"],Counter(p for x in key().values() for p in x),exhaustive())
