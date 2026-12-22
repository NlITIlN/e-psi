"""A010 annotation receipt: original failed Extra High attempt preserved separately."""
from a010_annotation_reference import *
from a010_local_plan import BASE
RAW={
 "qwen":("v36_a010_local_aggregation_qwen_final_2026-12-23.txt","b8c165aedf0863c892617ce59c207a2823c13c73ce3284a525950b71296bf60d"),
 "deepseek":("v36_a010_local_aggregation_deepseek_final_2026-12-23.txt","80f6934825a1fb8101d38c3c9836ff515ac5bedd9bb154bd2abf4b219cc1f435"),
 "studio":("v36_a010_local_aggregation_studio_high_final_2026-12-23.txt","ba17dad4f4e2b815b1f8c883aa9192d2d3fc7d88175adc142678cb109557ac21")
}
def build():
    d,b=load_frozen();texts={}
    for provider,(name,pin) in RAW.items():
        raw=(BASE/"evidence"/name).read_bytes()
        if sha(raw)!=pin:raise ValueError("raw provider digest")
        texts[provider]=raw.decode("utf8")
    initial=analyze(d,b,{n:texts[n] for n in ("qwen","deepseek")})
    aggregate=analyze(d,b,texts)
    aggregate.update(transport_sha256=sha(canonical(d)),blind_plan_sha256=sha(canonical(b)),raw_sha256={k:v[1] for k,v in RAW.items()},
        initial_wave=dict(planned=96,observed=64,qualified=64,studio_planned=32,studio_observed=0,studio_qualified=0,studio_effort="Extra High",studio_url="https://aistudio.google.com/prompts/1kBZ-ShApbff1SdzY2BaQNqwo1SfkVfI3",status="response ready but final text absent after one reload",initial_missing_preserved=True,per_provider=initial["per_provider"]),
        fallback_wave=dict(provider="studio",model="Gemini Neon",effort="High",url="https://aistudio.google.com/prompts/1HXirEOIUfJH1VmPCM-Dinm6Cg9Rt6d91",planned=32,observed=aggregate["per_provider"]["studio"]["observed"],qualified=aggregate["per_provider"]["studio"]["qualified"],same_blind_packet=True,initial_overwritten=False),
        provider_metadata={"qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/68cda5e8-5aee-4ae7-9418-87fb9575e01e"},"deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/e2e5ca41-c4ca-49f1-bd5c-7fb774ec365f"},"studio":{"model":"Gemini Neon","effort":"High fallback","url":"https://aistudio.google.com/prompts/1HXirEOIUfJH1VmPCM-Dinm6Cg9Rt6d91"}},
        mixed_effort_and_attempts=True,aggregate_distinct_provider_slots=96,attempted_slots_including_failed_initial_studio=128)
    return aggregate
def verify():
    raw=path("machine_annotation_receipt").read_bytes()
    if sha(raw)!=PIN or strict_json(raw)!=build():raise ValueError("receipt mismatch")
    return strict_json(raw)
PIN="7bb0f035362c482d1957f1c5aef036eb8ed66e84d9e8fe1594cc2b75ad463862"
if __name__=="__main__":
    d=build();b=canonical(d);path("machine_annotation_receipt").open("xb").write(b);print(sha(b),d["fully_qualified_slots"],d["unanimous_all_labels"])
