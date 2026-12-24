"""Dev276: prospective single-factor template control, no model generation in build."""
from pathlib import Path
import copy,hashlib,json
import ab_local_dev273_plan as prior
BASE=Path(__file__).resolve().parent
PRIOR_PIN="625ba20e5567f7f6fa960d45b8753bbea0ae7fbb2fe26c8af2b66d3f09ab2dfd"
PLAN=BASE/"evidence/v37_dev276_template_kwargs_control_plan.json"
PICKS=(0,3,6,9,16,20,24,28)
def req(ok,msg):
    if not ok:raise ValueError(msg)
def build():
    d=prior.load(PRIOR_PIN);rows=[]
    for j,k in enumerate(PICKS,1):
        a=copy.deepcopy(d["rows"][k]);a["prior_dispatch_id"]=a["dispatch_id"];a["dispatch_id"]=f"AB276-{j:02}";rows.append(a)
    out=copy.deepcopy(d);out.update(schema="v37_dev276_template_kwargs_control_plan",scope="New single-factor local transport/template diagnostic, exactly first frozen case per B and A annotation family by positional rule, not selected on observed answers. Prior strict and retrospective results unchanged; no independent scientific sample. Explicit enable_thinking false kwargs only; no grammar, no parser normalization for strict result.",prior_plan_sha256=PRIOR_PIN,prior_strict_observation_sha256="a9ee374f912aff31c542af8d9c82be2698550af2f158ed9220bf0211e1d204da",selection_rule="first of each three B cases; first of each four A contrast cases; no A-generation repeat",args=d["args"]+["--chat-template-kwargs",'{"enable_thinking":false}'],rows=rows,planned_by_mode={"B_exact":4,"A_annotation":4},run_directory="dev276-template-kwargs-4b-run")
    req(len(rows)==8 and [r["mode"] for r in rows]==["B_exact"]*4+["A_annotation"]*4,"subset")
    req(all(r["payload"]==d["rows"][k]["payload"] and r["prompt_sha256"]==d["rows"][k]["prompt_sha256"] for r,k in zip(rows,PICKS)),"payload drift")
    req(out["args"][:-2]==d["args"] and out["guard"]==d["guard"] and out["model"]==d["model"] and out["runtime"]==d["runtime"],"unmatched factor")
    return out
def load(pin):
    req(hashlib.sha256(PLAN.read_bytes()).hexdigest()==pin,"plan digest changed")
    d=json.loads(PLAN.read_bytes());req(d==build(),"replay mismatch");return d
if __name__=="__main__":
    d=build();PLAN.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(hashlib.sha256(PLAN.read_bytes()).hexdigest(),d["planned_by_mode"])
