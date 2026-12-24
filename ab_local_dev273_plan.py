"""Dev273: 4B local development-only A/B plan. No model calls in build."""
from pathlib import Path
import hashlib,json
from a_source_fidelity_dev272 import make_annotation_prompt
BASE=Path(__file__).resolve().parent
PINS={
"evidence/v37_dev269_split_a_b_development_plan.json":"53863cdb31ae064060ea97236c1bd59102f350179614827162a1b6d3fe3fbb63",
"evidence/v37_dev270_b_synthetic_input_cases.json":"3b39de7d15cc54a3aec6ac24092fa3510a3707fdaca6d03167d1b6944b32de6d",
"evidence/v37_dev272_a_source_fidelity_contrasts.json":"e95ebb134a74effa42eec4fb97c867c0b2cf37a12775815f4efc4f85cd034ecd",
"evidence/v37_dev272_a_source_fidelity_generation_prompts.json":"201a3e1326b52ab7a10914cbd30e438ccb6d18b11a57a9df7ff014bbd23f6f2c",
}
PLAN=BASE/"evidence/v37_dev273_ab_4b_local_run_plan.json"
MODEL={"file":"Qwen3-4B-Q4_K_M.gguf","alias":"qwen3-4b-q4km","sha256":"ab27b9bfa375a178d6cba48f3ad892b94b7739659dcc7aae8058ce0ffed6b328","bytes":2497280640}
RUNTIME={"relative_executable":"b60-cuda-runtime/bin/llama-server.exe","sha256":"8f3d4c007ce18d85ceb1258030510c4270a4a6d4cc6273a29ac348d4a580f9a9","version":"version: 1.1.1-dev (build 13171, commit 88405c1af)\nbuilt with Clang 22.1.8 for Windows x86_64","template_sha256":"87a2728cb8dc9fe424d624542f6060ec05a1d285ebbec578bb078900e33396b5"}
GUARD={"host_preload_bytes":6*2**30,"host_floor_bytes":2*2**30,"gpu_preload_mib":5400,"gpu_floor_mib":1536,"gpu_preload_util_percent_max":5,"gpu_preload_temp_c_max":70,"gpu_temp_c_cutoff":80,"disk_floor_bytes":2**30,"health_timeout_seconds":120,"request_timeout_seconds":90,"total_inference_seconds":900,"resource_poll_seconds":2}
ARGS=["--alias",MODEL["alias"],"--offline","--host","127.0.0.1","--port","17863","--no-ui","--no-warmup","-ngl","12","-c","2048","-np","1","-t","4","-tb","4","-b","512","-ub","128","--seed","42","--reasoning","off","--reasoning-format","none","--no-cache-prompt","--cache-ram","0","--jinja","--device","CUDA0","--split-mode","none","--main-gpu","0","--fit","off","--load-mode","none","--temp","0","--top-k","40","--top-p","0.95","--min-p","0.05","--repeat-penalty","1.0","--presence-penalty","0","--frequency-penalty","0"]
def req(ok,msg):
    if not ok:raise ValueError(msg)
def get(n):
    p=BASE/n;req(hashlib.sha256(p.read_bytes()).hexdigest()==PINS[n],"input drift: "+n);return json.loads(p.read_bytes())
def build():
    plan=get("evidence/v37_dev269_split_a_b_development_plan.json")
    b=get("evidence/v37_dev270_b_synthetic_input_cases.json")
    a=get("evidence/v37_dev272_a_source_fidelity_contrasts.json")
    g=get("evidence/v37_dev272_a_source_fidelity_generation_prompts.json")
    req(not any(plan["scientific_gates"].values()),"scientific scope")
    rows=[]
    def add(mode,i,prompt,tokens):
        payload=dict(model=MODEL["alias"],messages=[dict(role="user",content=prompt)],temperature=0,seed=42,max_tokens=tokens,stream=False,cache_prompt=False)
        rows.append(dict(mode=mode,id=i,dispatch_id=f"AB273-{len(rows)+1:02}",prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),payload=payload))
    for c in b["cases"]:add("B_exact",c["id"],c["prompt"],160)
    # Generation before author-contrast annotation, no retained chat history or prompt cache.
    for c in g["cases"]:add("A_generation",c["family"],c["prompt"],256)
    for c in a["cases"]:add("A_annotation",c["id"],make_annotation_prompt(c,a["rubric"]),160)
    req(len(rows)==32 and len({r["dispatch_id"] for r in rows})==32,"case roster")
    req([r["mode"] for r in rows]==["B_exact"]*12+["A_generation"]*4+["A_annotation"]*16,"run mode order")
    req(all(r["id"] not in r["payload"]["messages"][0]["content"] for r in rows),"ID exposed")
    return dict(schema="v37_dev273_ab_4b_local_run_plan",partition="method-development/evaluation",scope="New local 4B descriptive control, no training or scientific sample. B exact oracle, A generation and authored-contrast annotation separate. No grammar to measure format; no model-specific prompt repair or retry. One local offline server, single request in flight.",pins=PINS,model=MODEL,runtime=RUNTIME,guard=GUARD,args=ARGS,guard_rationale="4B file 2.497GB, fresh prospective 6GiB host preload allows model plus 2GiB floor and headroom. Prior 8B/14B 9GiB gate remains unchanged and is not waived. GPU/thermal cutoffs retained. No unrelated process closure.",run_directory="dev273-ab-4b-run",rows=rows,planned_by_mode={"B_exact":12,"A_generation":4,"A_annotation":16},actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False,external_source_dispatch=False)
def load(pin):
    req(hashlib.sha256(PLAN.read_bytes()).hexdigest()==pin,"plan digest changed")
    d=json.loads(PLAN.read_bytes());req(d==build(),"replay mismatch");return d
if __name__=="__main__":
    d=build();PLAN.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(hashlib.sha256(PLAN.read_bytes()).hexdigest(),d["planned_by_mode"])
