"""Immutable A011 first review wave: both completed responses and blank Studio attempt."""
from a011_annotation_reference import load_frozen,analyze,TRANSPORT_PIN,BLIND_PIN
from a011_local_plan import BASE,path
from b_runner_dev01 import canonical,sha,strict_json

RAW={
 "qwen":("v36_a011_lithium_scope_qwen_final_2026-12-23.txt","1538a3ae5872e546bacf972bbdc70c194cb8080e9ad9da72f1776210cf6dcfc9"),
 "deepseek":("v36_a011_lithium_scope_deepseek_final_2026-12-23.txt","e848031f172a4711796787ecf9eb4fba83fa46d1b6a18542645e96a988ceb90a")
}
def read_raw():
    t={}
    for provider,(name,pin) in RAW.items():
        b=(BASE/"evidence"/name).read_bytes()
        if sha(b)!=pin:raise ValueError("review raw digest")
        t[provider]=b.decode("utf8")
    return t

def build():
    d,b=load_frozen()
    a=analyze(d,b,read_raw())
    a.update(transport_sha256=TRANSPORT_PIN,blind_plan_sha256=BLIND_PIN,
        raw_sha256={k:v[1] for k,v in RAW.items()},
        provider_metadata={
            "qwen":{"model":"Qwen3.8-Max","url":"https://chat.qwen.ai/c/b2c956cd-a547-4eb7-abaf-d039d7573669","clipboard_chars":6741,"clipboard_rolling32":697163249},
            "deepseek":{"model":"DeepSeek DeepThink Search off","url":"https://chat.deepseek.com/a/chat/s/7b8333b6-1454-4cc0-ae85-78dfe3fdaff3","clipboard_chars":7534,"clipboard_rolling32":1839571728},
            "studio":{"model":"Gemini Neon","effort":"Extra High","url":"https://aistudio.google.com/prompts/16oQWEEc4tEhtlrikXAl0OK6N0tOwdLnN","status":"Response ready; no final text before or after one reload"}
        },first_wave=True,subsequent_wave_not_included=True,
        capture="Visible final Copy actions, transferred exact ASCII text with matching lengths and rolling checksums; not thought text.")
    return a
def verify():
    b=path("first_annotation_wave").read_bytes()
    if sha(b)!=PIN or strict_json(b)!=build():raise ValueError("first wave replay mismatch")
    return strict_json(b)
PIN="70bfd1c937576ecc6658124abd551855fd78629bc280c067fbe7c06b37a8240c"
if __name__=="__main__":
    d=build();b=canonical(d);path("first_annotation_wave").open("xb").write(b);print(sha(b))
