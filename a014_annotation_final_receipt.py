"""A014 three-final receipt; earlier two-final checkpoint remains immutable."""
from fractions import Fraction
from pathlib import Path
from b_runner_dev01 import canonical,sha
from a014_annotation_reference import load_frozen,analyze
from a014_annotation_two_final_receipt import PINS as PREVIOUS_RAW,PATH as PREVIOUS_PATH,ATTEMPTS as PREVIOUS_ATTEMPTS
from packet_partial_dev34 import PacketState,summary
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a014_bea_scope_annotation_2026-12-23.json'
PREVIOUS_SHA='f066a2f5938a092d9aa6c3ecf49b240bcc4f22edbd603c7f5a47d9cc63215bfa'
PINS={**PREVIOUS_RAW,'studio':'fe756418bca2caa1d1866eba89217508e850f81dff7de47d4f707fbad55cb5f6'}
ATTEMPTS=PREVIOUS_ATTEMPTS[:-1]+[('studio','Gemini Neon High','https://aistudio.google.com/prompts/1_VBbBMHWyXBRNtw4D9W__3rW60jJKP3R','retry_final_jsonl_recovered_from_history')]
def build():
    if sha(PREVIOUS_PATH.read_bytes())!=PREVIOUS_SHA:raise ValueError('two-final receipt changed')
    d,b=load_frozen()
    raw={p:(BASE/f'evidence/v36_a014_bea_scope_{p}_final_2026-12-23.txt').read_bytes() for p in PINS}
    if {p:sha(v) for p,v in raw.items()}!=PINS:raise ValueError('raw response digest')
    result=analyze(d,b,{p:v.decode('utf8') for p,v in raw.items()})
    states={}
    for p,c in result['per_provider'].items():
        states[p]=PacketState(c['planned'],c['observed'],c['structure_valid'],c['qualified'],
                              len(result['parse_errors'].get(p,[])),'final')
    out=summary(states.values())
    result.update(raw_sha256=PINS,previous_checkpoint_sha256=PREVIOUS_SHA,
        attempts=[dict(provider=p,model=m,url=u,status=s) for p,m,u,s in ATTEMPTS],
        packet_state={p:x.state for p,x in states.items()},
        full_response_contract={p:x.contract_complete for p,x in states.items()},
        packet_summary={k:str(v) if type(v) is Fraction else v for k,v in out.items()})
    return result
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['packet_summary'])