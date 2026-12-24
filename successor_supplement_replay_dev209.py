"""Named v3.7 prospective offline replay extension; historical 7-stage bundle is immutable."""
from pathlib import Path
import hashlib,importlib,json
BASE=Path(__file__).resolve().parent
PINS={
"offline_successor_replay_dev116.py":"413f270f55bca66c5bc637620659e976cf37da3ba1f2017723a38aca8eb841f9",
"evidence/v36_dev116_offline_successor_replay.json":"3b98a2b79e51942570867e793c63270b1cd1bcfda173d8ba09fe38feb373e183",
"evidence/v36_dev117_isolated_replay_receipt.json":"523208702b8a50d5be5342f0e5320efc20efb09ee57e2a668a8d4579703b99f3",
"static_adapter_dev207.py":"3e92cb4759025a4ab884c3b0c39cb29ea2192700366711ce045c0ded3cf075d0",
"static_mixture_dev26.py":"e61f3ff66fcba2be95cf1850c56ec38fddffa70625864cee250074f2fcc14eb5",
"static_adapter_reference_dev208.py":"9025048e59cff036cd7028f550de779025b51bbc0ed990f3ea9ade5db4c8de79",
"evidence/v37_dev207_static_adapter.json":"c5f42f71efdb739a5604dd1be990f8f06467480ab5c59359b3f466bf20d745e5",
"evidence/v37_dev208_independent_static_reference.json":"0e38087840e5dcbb02cc882ea27e5bafe9d860e95719b9acb2e5976cb78736b3",
"docs/E_Psi_Spec_v3_7_RU.md":"c28784ce9893f21f8316918f5285908e0db75fc5c44fb20bc14544bbed204f5a"
}
def digest(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def verify_pins():
    for path,sha in PINS.items():need(digest((BASE/path).read_bytes())==sha,"supplement pin mismatch "+path)
def read(path):return json.loads((BASE/path).read_bytes())
def match(actual,expected,label):
    need(actual==expected,label+" replay differs")
def run():
    verify_pins()
    old=read("evidence/v36_dev116_offline_successor_replay.json")
    old_iso=read("evidence/v36_dev117_isolated_replay_receipt.json")
    adapter=read("evidence/v37_dev207_static_adapter.json")
    ref=read("evidence/v37_dev208_independent_static_reference.json")
    # Verify transitive stage pins declared in R09 receipt before any execution.
    for f,h in adapter["source_pins"].items():need(digest((BASE/f).read_bytes())==h,"R09 source pin "+f)
    for f,h in ref["pins"].items():need(digest((BASE/f).read_bytes())==h,"independent reference pin "+f)
    legacy=importlib.import_module("offline_successor_replay_dev116").run()
    match(legacy,old,"legacy")
    need(digest(canonical(legacy))==old_iso["execution"]["canonical_output_sha256"],"isolated historical output hash")
    need(len(legacy["stages"])==7,"historical stage count")
    r9=importlib.import_module("static_adapter_dev207")
    p,responses=r9.fixture()
    need(p==adapter["plan"] and r9.sha(responses)==adapter["response_sha256"],"R09 fixture pin")
    x=r9.serial(r9.measure(p,responses,adapter["plan_sha256"]))
    match(x,adapter["output"],"R09")
    r=importlib.import_module("static_adapter_reference_dev208").verify()
    match(r,ref["result"],"independent exact reference")
    need(not x["scientific_admission"] and not x["historical_test_recovered"] and r["scientific_actual_n"]==0 and r["historical_ids_closed"]==0,"R09 scope")
    need(all(not legacy[k] for k in ("scientific_acceptance","historical_runner_complete","successor_adopted","model_training","calibration_access","holdout_access")),"old scope")
    stages=[dict(stage=s["stage"],canonical_sha256=s["generated_canonical_sha256"],kind="legacy_seven_stage_replay") for s in legacy["stages"]]
    stages.append(dict(stage="static_R09",canonical_sha256=digest(canonical(x)),kind="synthetic_plan_adapter"))
    return dict(schema="v37_dev209_offline_replay_supplement_v1",name="E+Psi* v3.7 prospective eight-stage technical replay candidate (not adopted)",pins=PINS,legacy_canonical_sha256=digest(canonical(legacy)),stages=stages,reference_checks=r,static_plan_sha256=adapter["plan_sha256"],static_response_sha256=adapter["response_sha256"],historical_unmapped_ids=adapter["historical_unmapped_ids"],historical_ids_closed=0,legacy_same_host_current_replay=True,legacy_isolated_receipt_rechecked=True,technical_replay_complete=True,historical_runner_complete=False,successor_adopted=False,scientific_acceptance=False,scientific_actual_n=0,new_model_calls=0,model_training=False,calibration_access=False,holdout_access=False)
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
