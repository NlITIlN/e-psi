"""A014 checkpoint of two final blind responses; Studio retry pending."""
from pathlib import Path
from b_runner_dev01 import canonical,sha
from a014_annotation_reference import load_frozen,analyze
from packet_partial_dev34 import PacketState,summary
from fractions import Fraction
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a014_bea_scope_annotation_two_final_2026-12-23.json'
PINS={
 'qwen':'7b5b06a66cc3b76b82ac808b3d498c18aa3e56a7eb84559dd3f3805044be2e79',
 'deepseek':'c0c49a7e205663a78ae3c45b04505403a4aa239954f072d4ad3b149563c48a18',
}
ATTEMPTS=[
 ('qwen','Qwen3.7-Plus','https://chat.qwen.ai/c/0fd1747e-705c-4de4-a889-da34e1199a03','final_jsonl'),
 ('deepseek','DeepSeek DeepThink','https://chat.deepseek.com/a/chat/s/db1021eb-17ec-46c0-a398-9e362d960405','final_jsonl'),
 ('studio','Gemini Neon High',None,'connection_interrupted_no_visible_rows'),
 ('studio','Gemini Neon High',None,'retry_running_at_checkpoint'),
]
def build():
    d,b=load_frozen()
    raw={p:(BASE/f'evidence/v36_a014_bea_scope_{p}_final_2026-12-23.txt').read_bytes() for p in PINS}
    if {p:sha(v) for p,v in raw.items()}!=PINS:raise ValueError('raw response digest')
    result=analyze(d,b,{p:v.decode('utf8') for p,v in raw.items()})
    states={}
    for p,c in result['per_provider'].items():
        states[p]=PacketState(c['planned'],c['observed'],c['structure_valid'],c['qualified'],
                              len(result['parse_errors'].get(p,[])),'final' if p in raw else 'unobserved')
    out=summary(states.values())
    result.update(raw_sha256=PINS,attempts=[dict(provider=p,model=m,url=u,status=s) for p,m,u,s in ATTEMPTS],
        packet_state={p:x.state for p,x in states.items()},
        full_response_contract={p:x.contract_complete if x.state=='final' else None for p,x in states.items()},
        packet_summary={k:str(v) if type(v) is Fraction else v for k,v in out.items()},
        pending_is_not_negative=True)
    return result
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['packet_summary'])