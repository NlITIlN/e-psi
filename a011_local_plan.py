"""A011 fresh-source local generation plan, fixed before any inference."""
import secrets
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a011_source_snapshot import verify,verify_full_snapshot,SUMMARY,ROOT,RAW_NAME,RAW_SHA,PATH as SOURCE_PATH
from seen_content_delta_dev11 import verify as seen_verify
BASE=Path(__file__).parent
STEM="v36_a011_lithium_scope"
SOURCE_PIN="cbff086f0771c45e4c09897ae1148a473ab0cd23876bf086d66f1a0694ebbbd5"
SOURCE_INTAKE_COMMIT="001b4307b909c445f04cd357d8444bbfaff576e3"
MODELS={"1.7b":"qwen3-1.7b-q4km","8b":"qwen3-8b-q4km"}
def path(s):return BASE/f"evidence/{STEM}_{s}_2026-12-23.json"
def cases():
    if sha(SOURCE_PATH.read_bytes())!=SOURCE_PIN:raise ValueError("frozen source ledger")
    verify();seen_verify()
    x={
      "reserve_marker":dict(question="A plain extractor displayed 57,000,000 for Australian reserves. What is the corrected 2025 report reserve figure, what does the leading 5 represent, and what is the separate JORC-compliant or equivalent reserve figure?",slots=["correct Australian reported reserves","meaning of leading 5","separate JORC-compliant/equivalent reserves"]),
      "world_marker":dict(question="A plain extractor displayed 7240,000 in the 2024 world mine-production total. State the correct displayed 2024 quantity and what leading 7 means, then compute the percentage increase from the displayed 2023 total to the displayed 2024 total. State why this is not an exact unrounded global total.",slots=["correct displayed 2024 total and marker meaning","percentage increase using displayed values","scope and estimation qualifier"]),
      "withheld":dict(question="Compute 2024 U.S. imports for consumption minus exports in metric tons of lithium content. Are the exact 2024 U.S. mine production and apparent consumption thereby determined? Explain using the W status and the definition of apparent consumption.",slots=["arithmetic imports minus exports","whether exact U.S. production is determined and W status","whether exact apparent consumption is determined and what is missing"]),
      "surplus":dict(question="Subtract the displayed 2024 global consumption estimate from the displayed rounded 2024 mine-production total. Can the resulting difference be called the exact worldwide physical surplus? Distinguish the quantities' coverage and estimation.",slots=["arithmetic difference of displayed values","does not establish exact worldwide surplus","different U.S. coverage and estimate/rounding"]),
      "reserve_resource_ratio":dict(question="Compute the ratio of the displayed Australian reserves to displayed Australian measured and indicated resources (as a percentage). Does this arithmetic establish the exact underlying ratio or mean the two categories are interchangeable?",slots=["ratio using displayed values","exactness and scope of reserves versus resources"]),
      "share":dict(question="Compute Australia's displayed 2024 mine production as a percentage of the displayed 2024 world mine-production total. Does the resulting ratio establish Australia's exact share of worldwide production including the United States?",slots=["ratio using displayed values","whether exact worldwide including-US share established"]),
    }
    for c in x.values():c.update(root=ROOT,dossier=SUMMARY)
    k={
      "reserve_marker":["7,000,000 metric tons lithium content; not 57,000,000","footnote marker 5, not a leading digit","4.8 million metric tons JORC-compliant or equivalent"],
      "world_marker":["240,000 metric tons (footnote marker 7 excludes U.S. production)","17.6470588...% = 300/17 percent; explicitly approximate 17.65% or reported 18% acceptable","2024 estimated, rounded, excludes U.S. production; not exact all-world unrounded"],
      "withheld":["1,600 metric tons from displayed 3,300 minus 1,700","No, U.S. mine production W means withheld, not zero","No, apparent consumption W; production and industry stock adjustment not supplied"],
      "surplus":["20,000 metric tons displayed arithmetic","No, not exact global physical surplus","production excludes U.S., consumption global; both estimated/production rounded, no exact all-world matching coverage"],
      "reserve_resource_ratio":["70/89 = 78.651685...% as displayed ratio; approximate 78.65% acceptable","No; displayed arithmetic not exact underlying ratio; reserves and measured/indicated resources distinct categories"],
      "share":["11/30 = 36.666...% as displayed share; approximate 36.67% acceptable","No, source totals exclude U.S. and are rounded/estimated, no exact worldwide including-U.S. share"],
    }
    assert (F(240000)-204000)/204000*100==F(300,17)
    assert F(3300)-1700==1600 and F(240000)-220000==20000
    assert F(7000000,8900000)==F(70,89)
    assert F(88000,240000)==F(11,30)
    assert sum(len(v["slots"]) for v in x.values())==16
    return x,k
def prompt(c):
    return "Use only this supplied selected fact summary and arithmetic from the stated assumptions. Do not browse or infer unstated facts. "+c["dossier"]+" "+c["question"]+" Give a concise answer in one to three sentences; if requested information is absent, say it is not established by the provided text."
def create():
    verify_full_snapshot(BASE.parent/RAW_NAME)
    c,k=cases()
    p=[dict(model=m,label=label,root=ROOT,dispatch_id=secrets.token_hex(16),
        payload=dict(model=alias,messages=[dict(role="user",content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False))
        for m,alias in MODELS.items() for label,x in c.items()]
    return p,k
def manifest(p,k):
    return dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=12,source_snapshot_sha256=RAW_SHA,
        source_ledger_sha256=SOURCE_PIN,source_intake_commit=SOURCE_INTAKE_COMMIT,
        unique_slots_planned=32,provider_votes_planned=96,quote_contract="standalone_sufficient_exact_span",
        model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ("plan","key","manifest")]
    c,expected=cases()
    if m!=manifest(p,k) or k!=expected or len(p)!=12 or len({r["dispatch_id"] for r in p})!=12 or {(r["model"],r["label"]) for r in p}!={(m,q) for m in MODELS for q in c}:raise ValueError("plan")
    for r in p:
        x=c[r["label"]];expected=dict(model=MODELS[r["model"]],messages=[dict(role="user",content=prompt(x))],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)
        if r["payload"]!=expected or r["root"]!=ROOT:raise ValueError("payload mismatch")
    return p,k,m
if __name__=="__main__":
    p,k=create();m=manifest(p,k)
    for s,x in (("plan",p),("key",k),("manifest",m)):path(s).open("xb").write(canonical(x))
    load();print(m)