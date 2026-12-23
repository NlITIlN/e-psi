"""Pinned A013 actual reviewer results; array salvage is diagnostic, not scoring."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a013_annotation_reference import load_frozen,analyze
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a013_bts_scope_annotation_2026-12-23.json'
PINS={
 'qwen':'f64534cbcc1c8fbdd1255fab288f5dd9fd5fe3532fcb012372dbca86b958bda2',
 'deepseek':'630f2a21f4b80eb8e97b8fd8868d259ff9e27a358ba3eed2ef7803139359f445',
 'studio':'9800720c2e1fdd7eb0123282de8d6724b7898ba6b983d56bbc7013524d7ad8b7',
}
ATTEMPTS=[
 ('qwen','Qwen4-Max','https://chat.qwen.ai/c/5d1fa0da-be0a-49ad-9ea0-d14569e81e83','quota_denied'),
 ('qwen','Qwen3.8-Max','https://chat.qwen.ai/c/8e6bc7b5-4b0b-40e3-8041-dc417b300fd3','quota_denied'),
 ('qwen','Qwen3.7-Plus','https://chat.qwen.ai/c/0d4b34d5-d82a-4196-9f45-5b3b0f1d6dd1','final_array_not_jsonl'),
 ('deepseek','DeepSeek DeepThink','https://chat.deepseek.com/a/chat/s/054628ed-3aa9-4587-a6dc-dd916d0e8e8e','final_jsonl'),
 ('studio','Gemini Neon Extra High',None,'temporary_tab_lost_final_unobserved'),
 ('studio','Gemini Neon Extra High','https://aistudio.google.com/prompts/1rhah6STq1hcVmMXCMdKJvtkDCJMhMyOo','finished_without_visible_final'),
 ('studio','Gemini Neon High','https://aistudio.google.com/prompts/1YPErutAUugXHuKGlMmulVUDl9Mc3WXIi','final_jsonl'),
]
def build():
    d,b=load_frozen()
    raw={p:(BASE/f'evidence/v36_a013_bts_scope_{p}_final_2026-12-23.txt').read_bytes() for p in PINS}
    if {p:sha(v) for p,v in raw.items()}!=PINS:raise ValueError('raw response digest')
    texts={p:v.decode('utf8') for p,v in raw.items()}
    result=analyze(d,b,texts)
    # Original parser admits individually valid standalone lines even in a malformed
    # response. Whole-response contract failure remains explicit; do not score
    # the normalized array as if those 35 other slots were emitted as JSONL.
    array=strict_json(raw['qwen'])
    if not isinstance(array,list):raise ValueError('expected raw array')
    diagnostic=analyze(d,b,{'qwen':'\n'.join(canonical(r).decode('utf8').strip() for r in array)})
    result.update(raw_sha256=PINS,attempts=[dict(provider=p,model=m,url=u,status=s) for p,m,u,s in ATTEMPTS],
        full_response_contract={'qwen':False,'deepseek':True,'studio':True},
        strict_slot_qualified=sum(p.get('qualified',0) for p in result['per_provider'].values()),
        qwen_array_diagnostic=dict(rows=len(array),not_primary_score=True,
            counts=diagnostic['per_provider']['qwen'],
            insufficient_witnesses=[dict(model=r['model'],label=r['label'],slot=r['slot']) for r in diagnostic['rows'] if r['provider']=='qwen' and r['F_with_missing_witness']],
            unqualified_quotes=[dict(model=r['model'],label=r['label'],slot=r['slot']) for r in diagnostic['rows'] if r['provider']=='qwen' and not r['qualified']]))
    return result
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['strict_slot_qualified'],d['qwen_array_diagnostic']['counts'])
