"""A016 two-final receipt, unobserved Studio preserved."""
from b_runner_dev01 import BASE,canonical,sha,strict_json
from a016_witness_atomic_reference import analyze
PATH=BASE/'evidence/v36_a016_witness_annotation_2026-12-23.json'
PINS={'qwen':'6303d73253bc8913c6739f543d872f8ee55ddcb4e469abc6fc8ebf9939f368de','deepseek':'eccb1783f6656221f553b3b254d986c1b81da73fbc712f35f8f32148b1530c99'}
def build():
    raw={p:(BASE/f'evidence/v36_a016_witness_{p}_final_2026-12-23.txt').read_bytes() for p in PINS}
    if {k:sha(v) for k,v in raw.items()}!=PINS:raise ValueError('raw response digest')
    d=analyze({k:v.decode('utf8') for k,v in raw.items()})
    d.update(raw_sha256=PINS,attempts=[{'provider':'qwen','model':'Qwen3.7-Plus','url':'https://chat.qwen.ai/c/8d180aff-6f6c-4107-9977-89a5a69cca6d','status':'final'},{'provider':'deepseek','model':'DeepSeek DeepThink Search off','url':'https://chat.deepseek.com/a/chat/s/649e6ac0-f893-4cd1-a675-8a55a3f9cc22','status':'final'},{'provider':'studio','status':'not_submitted_daily_limit'}])
    return d
if __name__=='__main__':
    d=build()
    assert canonical(d)==PATH.read_bytes()
    print(sha(PATH.read_bytes()),d['per_provider'])