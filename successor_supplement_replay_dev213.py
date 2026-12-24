"""Named v3.7 prospective nine-stage replay; immutable Dev209 predecessor."""
from pathlib import Path
import hashlib,importlib,json
BASE=Path(__file__).resolve().parent
PINS={
"successor_supplement_replay_dev209.py":"f850c61dc60a4e4078e262e4d75b8c7cf7ad24a96f61f86ab5c2e5eafb7c0d38",
"evidence/v37_dev209_actual_cli_receipt.json":"5067280bbd296d11eadc1c264948f0d35b4e52d9eda7376142c621dfbba40879",
"longitudinal_adapter_dev210.py":"7a051d78de291981e0e5f3c09720ebfdfcf116db735fab8b4d8e1c9277899bf6",
"longitudinal_reference_dev211.py":"b0ed6b514de9abb0d0574b87c1fb2056ef7f661b25dea27709df247938aeb06e",
"panel_guard_dev212.py":"c48d22e05ff272f63c17bfd5613c5814118888a91cab0462f29970b797805403",
"evidence/v37_dev210_longitudinal_adapter.json":"b1e476945c0b7f9ab6ce8ec88d3fcc9af6ec5bf73725b48bacbcad7a4042ada5",
"evidence/v37_dev211_independent_longitudinal_reference.json":"32ed51a19255d2bd617eb24c6229ed01b2e6b2ecde7665f1c31669522b8de766",
"evidence/v37_dev212_panel_guard.json":"c81d40e6e35b1c16660addeffad12483e1435f010ea7ee96c5d624b3f46441dc",
}
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def need(x,m):
    if not x:raise ValueError(m)
def match(a,b,label):need(a==b,label+" replay differs")
def read(f):return json.loads((BASE/f).read_bytes())
def verify(pins):
    for f,h in pins.items():need(digest((BASE/f).read_bytes())==h,"Dev213 pin mismatch "+f)
def run():
    verify(PINS)
    old=read("evidence/v37_dev209_actual_cli_receipt.json")
    dyn=read("evidence/v37_dev210_longitudinal_adapter.json")
    ref=read("evidence/v37_dev211_independent_longitudinal_reference.json")
    pan=read("evidence/v37_dev212_panel_guard.json")
    for d in (dyn,ref,pan):verify(d["pins"])
    prev=importlib.import_module("successor_supplement_replay_dev209").run()
    match(prev,old["result"],"eight-stage predecessor")
    need(old["exit"]==0 and len(prev["stages"])==8,"predecessor receipt")
    d=importlib.import_module("longitudinal_adapter_dev210")
    p,r=d.fixture();h=d.sha(p)
    match(p,dyn["plan"],"plan");match(h,dyn["plan_sha256"],"plan hash");match(d.sha(r),dyn["complete_response_sha256"],"complete rows")
    full=d.serial(d.analyze(p,r,h));match(full,dyn["complete_result"],"complete longitudinal")
    rr=[x for x in r if not(x["unit"]=="fictional-unit-t" and x["turn"]>=2)]+[dict(unit="fictional-unit-t",turn=2,status="attrited",category=None)]
    match(d.sha(rr),dyn["attrition_response_sha256"],"attrition rows")
    attr=d.serial(d.analyze(p,rr,h));match(attr,dyn["attrition_result"],"attrition longitudinal")
    reference=importlib.import_module("longitudinal_reference_dev211").verify();match(reference,ref["result"],"labeled unit direct oracle")
    g=importlib.import_module("panel_guard_dev212")
    pp,xx,bb,ll,cc=g.fixtures();ph=g.sha(pp)
    match(pp,pan["plan"],"panel plan");match(ph,pan["plan_sha256"],"panel plan hash")
    match(xx,pan["points"],"point roster");match(bb,pan["intervals"],"interval roster")
    match(ll,pan["independent_law"],"independent law");match(cc,pan["correlated_law"],"correlated law")
    match(g.sha(ll),pan["law_sha256"],"independent law digest");match(g.sha(cc),pan["correlated_law_sha256"],"correlated law digest")
    panel_cases={name:d.serial(g.evaluate(pp,ph,xx,bb,law,g.sha(law) if law else None,"fictional-00" if law else None)) for name,law in [("independent",ll),("correlated",cc),("without_evidence",None)]}
    for k,v in panel_cases.items():match(v,pan[k],"panel "+k)
    need(all(not v["scientific_admission"] and v["empirical_reliability"] is None for v in panel_cases.values()),"panel scope")
    need(all(not z["scientific_admission"] and not z["historical_test_recovered"] for z in (full,attr)),"longitudinal scope")
    need(reference["historical_ids_closed"]==reference["scientific_actual_n"]==0,"reference scope")
    need(all(not prev[k] for k in ("historical_runner_complete","successor_adopted","scientific_acceptance","model_training","calibration_access","holdout_access")),"predecessor scope")
    payload=dict(complete=full,attrition=attr,reference=reference,panel=panel_cases)
    stages=prev["stages"]+[dict(stage="dynamics_panel_R11",canonical_sha256=digest(canonical(payload)),kind="synthetic_plan_adapter_and_finite_reference")]
    return dict(schema="v37_dev213_offline_replay_supplement_v1",name="Prospective nine-stage technical replay candidate (not adopted)",pins=PINS,predecessor_canonical_sha256=digest(canonical(prev)),legacy_canonical_sha256=prev["legacy_canonical_sha256"],stages=stages,r11_reference=reference,r11_panel_joint_coverage={k:v["fictional_coverage"]["joint_coverage"] if v["fictional_coverage"] else None for k,v in panel_cases.items()},historical_unmapped_ids=prev["historical_unmapped_ids"],historical_ids_closed=0,technical_replay_complete=True,historical_runner_complete=False,successor_adopted=False,scientific_acceptance=False,scientific_actual_n=0,new_model_calls=0,model_training=False,calibration_access=False,holdout_access=False)
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
