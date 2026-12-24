"""Named v3.7 prospective ten-stage replay; immutable Dev213 predecessor."""
from pathlib import Path
import hashlib,importlib,json
BASE=Path(__file__).resolve().parent
PINS={
"successor_supplement_replay_dev213.py":"19f116b4ef7a5c9d70de37e39b48dc147ba8060e67d916f55d35be56fe44408c",
"evidence/v37_dev213_actual_cli_receipt.json":"111e37a6d13d3d601d3b01ce6ff62c971a39c1c0502f3538b715e48cbcc3d7b0",
"episode_projection_dev216.py":"73fea52dce3e2e9cece7852f92e8a36782508ab4e8c46c3fe551820c2ccc766e",
"episode_projection_reference_dev217.py":"a4ddb785eccf93aa769a26cdc92f8dde8ec8739f41e2103c7050d8212989182f",
"evidence/v37_dev216_episode_projection.json":"9e4e560b23f119cf169fa771891ce428ef6cd6acc91ac330de393368ee5c17e8",
"evidence/v37_dev217_episode_projection_reference.json":"57fbbf8bb118af3eb5c11694f90fb8058c474cc295ad414054f72a16f0189cb3"
}
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def need(x,m):
    if not x:raise ValueError(m)
def match(a,b,label):need(a==b,label+" replay differs")
def read(f):return json.loads((BASE/f).read_bytes())
def verify(pins):
    for f,h in pins.items():need(digest((BASE/f).read_bytes())==h,"Dev218 pin mismatch "+f)
def run():
    verify(PINS)
    old=read("evidence/v37_dev213_actual_cli_receipt.json")
    ep=read("evidence/v37_dev216_episode_projection.json")
    ref=read("evidence/v37_dev217_episode_projection_reference.json")
    for d in (ep,ref):verify(d["pins"])
    prev=importlib.import_module("successor_supplement_replay_dev213").run()
    match(prev,old["result"],"nine-stage predecessor")
    need(old["exit"]==0 and len(prev["stages"])==9,"predecessor receipt")
    d=importlib.import_module("episode_projection_dev216")
    cases={}
    for empty in (False,True):
        args=d.fixture(empty);z=d.project(*args);d.validate(z,*args)
        match(z,ep["cases"][str(empty)],"episode projection "+str(empty))
        for card in (z["user_card"],z["research_card"]):
            need(not card["scientific_admission"] and card["route"]=="research_only" and card["semantic_assessment"]["state"]=="unknown" and card["semantic_assessment"]["value"] is None,"episode scope")
        cases[str(empty)]=z
    r=importlib.import_module("episode_projection_reference_dev217").verify()
    match(r,ref["result"],"independent labeled slots")
    need(r["historical_ids_closed"]==r["scientific_actual_n"]==0,"reference scope")
    need(all(not prev[k] for k in ("historical_runner_complete","successor_adopted","scientific_acceptance","model_training","calibration_access","holdout_access")),"predecessor scope")
    payload=dict(cases=cases,reference=r)
    stages=prev["stages"]+[dict(stage="episode_projection_R12",canonical_sha256=digest(canonical(payload)),kind="synthetic_view_projection_and_slot_reference")]
    return dict(schema="v37_dev218_offline_replay_supplement_v1",name="Prospective ten-stage technical replay candidate (not adopted)",pins=PINS,predecessor_canonical_sha256=digest(canonical(prev)),legacy_canonical_sha256=prev["legacy_canonical_sha256"],stages=stages,r12_reference=r,r12_view_manifests={k:v["manifest"] for k,v in cases.items()},historical_unmapped_ids=prev["historical_unmapped_ids"],historical_ids_closed=0,technical_replay_complete=True,historical_runner_complete=False,successor_adopted=False,scientific_acceptance=False,scientific_actual_n=0,new_model_calls=0,model_training=False,calibration_access=False,holdout_access=False)
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
