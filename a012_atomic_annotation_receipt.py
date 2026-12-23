"""Actual A012 machine-annotation receipt. No model training or independent gold."""
from a012_atomic_annotation_reference import analyze,PROVIDERS
from a012_atomic_prereg import ART,BASE
from b_runner_dev01 import canonical,sha,strict_json
PATH=BASE/"evidence/v36_a012_atomic_machine_annotation_2026-12-23.json"
RAW={"qwen":"46965c584b81a85b504e256c351155f6d1db3f3f1fa03657885cd54014049958",
     "deepseek":"1a8ad2d10a2d76a4010c3ee021140464faec60f378dc0d6711771a4961368849",
     "studio":"3d1eb777e3c1a6f3b1e92178e309f9b43b869abfeccd7513b5a746f0dadd071b"}
URL={"qwen":"https://chat.qwen.ai/c/0af7f8c2-bc3b-4a8f-87c4-70656d37865e",
     "deepseek":"https://chat.deepseek.com/a/chat/s/d855756d-6c75-4e53-9ff3-c0386637fd65",
     "studio":"https://aistudio.google.com/prompts/1CqHsVDbrioePVNhHyiqeHp4NFY1dR-sf"}
MODEL={"qwen":"Qwen3.8-Max","deepseek":"DeepSeek DeepThink Search off","studio":"Gemini Neon Extra High all tools off"}
ROLL={"qwen":3032562912,"deepseek":2680864702,"studio":3953448854}
def build():
    texts={}
    for p,pin in RAW.items():
        raw=(ART/(p+"_final.txt")).read_bytes()
        if sha(raw)!=pin:raise ValueError("provider raw pin")
        s=raw.decode("utf8");h=0
        for c in s:h=(h*31+ord(c))&0xffffffff
        if len(s)!=3642 or h!=ROLL[p]:raise ValueError("capture checksum")
        texts[p]=s
    d=analyze(texts);g={}
    for r in d["rows"]:
        if r["qualified"]:
            g.setdefault((r["case"],r["slot"]),[]).append(r["observation"]["quote"])
    d.update(provider_metadata={p:dict(model=MODEL[p],url=URL[p],chars=3642,rolling32=ROLL[p],sha256=RAW[p]) for p in PROVIDERS},
       capture={"studio":"literal editable response text; Stop editing without edits","qwen":"verified final response Copy action",
                "deepseek":"exact rendered final ASCII text; stale clipboard rejected"},
       all_qualifying_provider_quotes_identical_by_slot=sum(len(v)==3 and len(set(v))==1 for v in g.values()),
       identical_present_quotes_by_slot=sum(len(v)==3 and len(set(v))==1 and v[0] is not None for v in g.values()),
       independent_sample_claimed=False,attempted_slots=96,initial_review_failures=0)
    return d
def verify():
    raw=PATH.read_bytes()
    if sha(raw)!=PIN or strict_json(raw)!=build():raise ValueError("receipt mismatch")
    return strict_json(raw)
PIN="4f3c2714c08f79580a73ad3f22647de3a6117b5827a2bf3ed258ed99ae409bb9"
if __name__=="__main__":
    d=build();raw=canonical(d);PATH.open("xb").write(raw)
    print(sha(raw),d["per_provider"],d["fully_qualified_slots"],d["unanimous_coverage_truth"],d["unanimous_all_labels"])
