"""Prospective local generation transfer on previously seen public-source families."""
import secrets
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a009_denominator_dev06 import BLS,SED
from a010_aggregation_reference import count_bin,joint_interval,weighted_displayed
from fractions import Fraction as F
BASE=Path(__file__).parent
STEM="v36_a010_local_aggregation"
MODELS={"1.7b":"qwen3-1.7b-q4km","8b":"qwen3-8b-q4km"}
def path(s):return BASE/f"evidence/{STEM}_{s}_2026-12-23.json"
def cases():
    b="bls_atus_2025_cps_linked";s="ncses_sed_2024"
    out={
      "b_weighted":dict(root=b,dossier=BLS,question="Hypothetically assign exactly 5/7 weight to the displayed weekday population mean and 2/7 to the displayed weekend/holiday mean. Compute the weighted average of those two displayed numbers in hours per day. Is this calculation necessarily the exact unrounded survey population mean?",slots=["weighted average of displayed values under the hypothetical weights","whether calculation establishes exact unrounded survey population mean"]),
      "b_equal":dict(root=b,dossier=BLS,question="Calculate the simple equal-weight mean of the displayed weekday and weekend/holiday population means in hours per day. Does it equal the reported all-day population mean? Explain the difference without claiming knowledge of the actual survey weights.",slots=["equal-weight arithmetic mean","comparison with reported all-day population mean","actual weights not established"]),
      "b_scope":dict(root=b,dossier=BLS,question="Can the exact underlying all-day mean be derived by combining the weekday and weekend/holiday estimates without further information? Name what would be needed, distinguishing weights from published rounded estimates.",slots=["whether exact combined mean is established","actual mixture weights","unrounded within-group estimates"]),
      "s_joint":dict(root=s,dossier=SED,question="What was the exact integer number of recipients who both completed the survey and had earned a PhD? If unknown, explain whether the two published percentages alone establish the overlap.",slots=["actual intersection count known or unknown","whether marginal percentages establish intersection"]),
      "s_range":dict(root=s,dossier=SED,question="Assume hypothetically BOTH displayed percentages were independently rounded to the nearest 0.1 percentage point using ties-to-even and 58,131 is exact. Without assuming independence of the two events, give the sharp smallest and largest possible INTEGER counts of recipients who both completed the survey and earned a PhD. Explain.",slots=["sharp lower bound under rounding assumption","sharp upper bound under rounding assumption","joint-event dependence not assumed"]),
      "s_product":dict(root=s,dossier=SED,question="Compute the purely illustrative arithmetic product 58,131 times the two displayed proportions 0.915 and 0.985. Does this determine the actual number of PhD recipients who completed the survey? Explain.",slots=["product of displayed values","whether actual integer overlap established","independence and rounding assumptions"]),
    }
    key={
      "b_weighted":["348/175 hours/day = 1.988571... (reasonable explicit rounding accepted as approximate, not exact 1.99)","No; hypothetical weights, rounded inputs; not exact underlying population estimate."],
      "b_equal":["2.07 hours/day","No; displayed all-population 1.99 differs; 2.07 equally weights group means.","Actual survey mixture weights not established by the supplied summary."],
      "b_scope":["No, not exactly.","Actual population mixture weights needed.","Exact unrounded subgroup means needed."],
      "s_joint":["Not stated/unknown.","Marginals alone do not identify their joint count; independence not assumed."],
      "s_range":["52,260","53,218","Integer marginal intervals 53161..53218 and 57230..57288 imply Frechet bounds; no independence."],
      "s_product":["52,392.017025 (displayed-input arithmetic, approximate answer explicitly marked approximate acceptable)","No; product is fractional and does not determine actual overlap.","Would require independence for a probabilistic product relation and unrounded percentages; neither is supplied."],
    }
    assert weighted_displayed(['1.88','2.26'],[F(5,7),F(2,7)])==F(348,175)
    assert joint_interval(58131,count_bin(58131,'.915','.001'),count_bin(58131,'.985','.001'))==(52260,53218)
    return out,key
def prompt(c):
    return "Use only this supplied selected fact summary and arithmetic from the stated assumptions. Do not browse or infer unstated facts. "+c["dossier"]+" "+c["question"]+" Give a concise answer in one to three sentences; if requested information is absent, say it is not established by the provided text."
def create():
    c,k=cases();rows=[]
    for tag,alias in MODELS.items():
        for label,x in c.items():
            rows.append(dict(model=tag,label=label,root=x["root"],dispatch_id=secrets.token_hex(16),payload=dict(model=alias,messages=[dict(role="user",content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)))
    return rows,k
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ("plan","key","manifest")]
    if m!=dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False):raise ValueError("manifest mismatch")
    c,expected=cases()
    if k!=expected or len(p)!=12 or len({r["dispatch_id"] for r in p})!=12 or {(r["model"],r["label"]) for r in p}!={(m,q) for m in MODELS for q in c}:raise ValueError("roster/key")
    for r in p:
        x=c[r["label"]];expected=dict(model=MODELS[r["model"]],messages=[dict(role="user",content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)
        if r["payload"]!=expected or r["root"]!=x["root"]:raise ValueError("payload mismatch")
    return p,k,m
if __name__=="__main__":
    p,k=create();m=dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
    for s,x in (("plan",p),("key",k),("manifest",m)):path(s).open("xb").write(canonical(x))
    load();print(m)
