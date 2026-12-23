"""A015 response evidence; policy conformance is not general entailment or human gold."""
from fractions import Fraction
from pathlib import Path
from b_runner_dev01 import canonical,sha
from a015_gap_atomic_reference import analyze
from packet_partial_dev34 import PacketState,summary
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a015_gap_atomic_annotation_2026-12-23.json'
PINS={'qwen':'d238b2672c9f5413e281df1cdfbcbdf48ed33bc11fba9d5b4da67400303a896d',
      'deepseek':'f97295c8c4ec1f7f544548aa717a68d782f888b93f7de6ec4af14acc489c78de'}
ATTEMPTS=[('qwen','Qwen3.7-Plus','https://chat.qwen.ai/c/7aa86373-f34b-440c-933c-b48e9e0a8032','final'),
          ('deepseek','DeepSeek DeepThink Search off','https://chat.deepseek.com/a/chat/s/9e0e8f15-f5bb-4f81-a0c9-85eb888f174a','final'),
          ('studio','Gemini Neon Extra High','https://aistudio.google.com/prompts/1kr1CMb5gV06kwaPQhGvodoZnwxMx5r0Z','empty_final'),
          ('studio','Gemini Neon High','https://aistudio.google.com/prompts/1kr1CMb5gV06kwaPQhGvodoZnwxMx5r0Z','rate_limit_no_final_reset_approximately_11_MSK')]
def build():
    raw={p:(BASE/f'evidence/v36_a015_gap_atomic_{p}_final_2026-12-23.txt').read_bytes() for p in PINS}
    if {p:sha(v) for p,v in raw.items()}!=PINS:raise ValueError('raw response digest')
    d=analyze({p:r.decode('utf8') for p,r in raw.items()})
    states={}
    for p,c in d['per_provider'].items():
        states[p]=PacketState(c['planned'],c['observed'],c['structure_valid'],c['qualified'],
                              len(d['errors'][p]),'final' if p in raw else 'unobserved')
    s=summary(states.values())
    # F/I was not defined in the frozen instructions. Preserve it as observed only, do not claim semantic agreement.
    d.update(raw_sha256=PINS,attempts=[dict(provider=p,model=m,url=u,status=s) for p,m,u,s in ATTEMPTS],
             packet_state={p:x.state for p,x in states.items()},full_response_contract={p:x.contract_complete for p,x in states.items()},
             packet_summary={k:str(v) if type(v) is Fraction else v for k,v in s.items()},
             fidelity_enum_defined_in_packet_but_semantics_underspecified=True,
             fidelity_not_scored_as_truth=True,strict_policy_not_general_entailment=True)
    return d
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['packet_summary'],d['per_provider'],d['paired'])