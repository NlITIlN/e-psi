"""Audit exact complete C blind packets missing from earlier normalized denylist deltas."""
from pathlib import Path
import subprocess
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,evaluate
BASE=Path(__file__).parent
SNAP='24f28f65683d913145363a6e512061f8802a3a96'
PATH=BASE/'evidence/v36_c_blind_packet_seen_dev52.json'
BATCHES={'c44_live':'c44','c45_scope_atomic':'c45','c46_scope_context':'c46'}
PROVIDERS=('qwen','deepseek','studio')
def require(x,msg):
    if not x:raise ValueError(msg)
def git(*a):return subprocess.check_output(['git',*a],cwd=BASE)
def at(p):return git('show',SNAP+':'+p)
def hashes(obj):
    out=set()
    if isinstance(obj,dict):
        if 'normalized_content_sha256' in obj:out.update(obj['normalized_content_sha256'])
        for v in obj.values():out|=hashes(v)
    elif isinstance(obj,list):
        for v in obj:out|=hashes(v)
    return out
def build():
    files=git('ls-tree','-r','--name-only',SNAP,'evidence').decode().splitlines()
    delta=[x for x in files if x.endswith('.json') and any(w in x for w in ('seen_delta','seen_content_delta','seen_prompt_delta','eval_root_blacklist','eval_root_extension','source_intake'))]
    old=set().union(*(hashes(strict_json(at(p))) for p in delta))
    packets=[];blocks=[]
    for folder,sfx in BATCHES.items():
        path='evidence/'+folder+'/'
        d=strict_json(at(path+'seen_delta.json'));roots=[x['root'] for x in d['blocks']]
        m=strict_json(at(path+('blind_plan.json' if sfx=='c44' else 'manifest.json')))
        observed=[]
        for provider in PROVIDERS:
            p=path+provider+'_'+sfx+'.txt';raw=at(p);h=sha(raw)
            expect=m['provider'][provider]['sha256'] if sfx=='c44' else m['packet_sha256'][provider]
            require(h==expect,'pinned packet hash')
            n=digest(raw.decode('utf-8'));observed.append(n)
            packets.append(dict(path=p,sha256=h,normalized_sha256=n,bytes=len(raw),roots=roots,already_in_enumerated_normalized_hashes=n in old))
        for root in roots:blocks.append(dict(root=root,aliases=[],urls=[],normalized_content_sha256=sorted(set(observed)),templates=[],core=False,scientific_admission=False))
    require(len(packets)==9 and len({x['sha256'] for x in packets})==9,'packet census')
    return dict(schema='v36_blind_packet_seen_dev52_v1',snapshot=SNAP,scanned_delta_count=len(delta),enumerated_old_hashes=len(old),packets=packets,blocks=blocks,
        independence_verified=False,admitted=False,scientific_acceptance=False,model_training=False)
def packet_screen(candidate,receipt):
    require(receipt==build(),'packet delta mismatch')
    return evaluate(candidate,{'blocks':receipt['blocks']})
def screen(candidate):
    from b_prior_value_dev49_plan import screen_b49
    old=screen_b49(candidate);new=packet_screen(candidate,strict_json(PATH.read_bytes()))
    direct=set(old['direct_collisions'])|set(new['collisions']);linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),len(d['packets']),sum(not p['already_in_enumerated_normalized_hashes'] for p in d['packets']),d['scanned_delta_count'],d['enumerated_old_hashes'])
