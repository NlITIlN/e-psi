"""Dev40 exact peer excerpt checks plus independent mathematical results."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from paired_covariance_dev40 import checks
BASE=Path(__file__).parent
SOURCE=BASE/'evidence/v36_dev36_review_exact_excerpts_2026-12-23.json'
SOURCE_PIN='1f8e6a79c5a39212618222381167c5448cc86c6afdb61cba7df3b6650848716a'
PATH=BASE/'evidence/v36_dev40_peer_covariance_2026-12-23.json'
def rolling(s):
    v=0
    for ch in s:v=(v*31+ord(ch))&0xffffffff
    return v
def build():
    raw=SOURCE.read_bytes()
    if sha(raw)!=SOURCE_PIN:raise ValueError('review excerpt digest')
    d=strict_json(raw)
    if {r['provider'] for r in d['providers']}!={'qwen','deepseek','studio'}:raise ValueError('provider roster')
    n=0
    for r in d['providers']:
        for e in r['excerpts']:
            t=e['text']
            if not 0<=e['start']<e['end']<=r['raw_length'] or e['end']-e['start']!=len(t) or rolling(t)!=e['rolling']:raise ValueError('excerpt bounds or fingerprint')
            n+=1
    return dict(schema='methodology_dev40_peer_covariance_v1',exact_excerpt_count=n,excerpt_sha256=SOURCE_PIN,
        provider_status={p:'observed_final' for p in ('qwen','deepseek','studio')},complete_raw_archived=False,
        findings=['all baseline verified, m=3 required for correlation 4/7',
          'Qwen deterministic correlation undefined, not rho=1',
          'Qwen suggested downward optimum shift not general; Dev37 feasible counterexample',
          'full PSD rather than local principal constraints',
          'Studio split within/between-pair correlations and nonattainment example independently verified',
          'Gaussian efficient Fisher information verified under interior normal likelihood, not model-output sample size',
          'all reviewers distinguish source publication from exactness; historical labels preserved'],
        math=checks(),scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    d=build();b=canonical(d);PATH.open('xb').write(b);print(sha(b),d['math'])