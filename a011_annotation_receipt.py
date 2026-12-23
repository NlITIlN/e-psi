"""A011 final receipt, appends separate Studio High retry to immutable first wave."""
from a011_annotation_reference import load_frozen,analyze,TRANSPORT_PIN,BLIND_PIN
from a011_annotation_wave1 import verify as first_verify,read_raw,RAW as FIRST_RAW,PIN as FIRST_PIN
from a011_local_plan import BASE,path
from b_runner_dev01 import canonical,sha,strict_json

STUDIO_NAME="v36_a011_lithium_scope_studio_high_final_2026-12-23.txt"
STUDIO_PIN="7ecbba22edf0adfda0e46bee3c11bec3106e73a05439b8de8a8848e61491da78"

def build():
    first=first_verify()
    raw=(BASE/"evidence"/STUDIO_NAME).read_bytes()
    if sha(raw)!=STUDIO_PIN:raise ValueError("studio raw digest")
    texts=read_raw()
    texts["studio"]=raw.decode("utf8")
    d,b=load_frozen()
    result=analyze(d,b,texts)
    result.update(transport_sha256=TRANSPORT_PIN,blind_plan_sha256=BLIND_PIN,
        first_wave_sha256=FIRST_PIN,first_wave_unmodified=True,
        initial_wave=dict(planned=96,observed=64,qualified=63,studio_observed=0,studio_qualified=0,
            studio_effort="Extra High",studio_url=first["provider_metadata"]["studio"]["url"]),
        fallback_wave=dict(planned=32,observed=result["per_provider"]["studio"]["observed"],
            qualified=result["per_provider"]["studio"]["qualified"],model="Gemini Neon",effort="High",
            url="https://aistudio.google.com/prompts/1buyamjx4bX1If_LYJJ9isMPjLBFykmzO",same_input_packet=True,
            original_failure_overwritten=False,editor_chars=7854,editor_rolling32=75084409),
        raw_sha256={**{k:v[1] for k,v in FIRST_RAW.items()},"studio":STUDIO_PIN},
        planned_distinct_provider_slots=96,planned_attempt_slots_including_failed_first_studio=128,
        mixed_effort_and_attempts=True,not_independent_replicates=True)
    return result
def verify():
    raw=path("machine_annotation_receipt").read_bytes()
    if sha(raw)!=PIN or strict_json(raw)!=build():raise ValueError("final receipt mismatch")
    return strict_json(raw)
PIN="8f8ec371c43ab927e61628642db146976cb4373cad06101f451cc6e234a03366"
if __name__=="__main__":
    d=build();b=canonical(d);path("machine_annotation_receipt").open("xb").write(b)
    print(sha(b),d["per_provider"],d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"])
