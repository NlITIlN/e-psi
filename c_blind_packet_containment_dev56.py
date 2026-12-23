"""Prospective bounded complete normalized known-packet containment, not semantic dedup."""
from pathlib import Path
import time,copy
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import norm,digest,evaluate
import c_blind_packet_seen_dev52 as d52
BASE=Path(__file__).parent
PIN='da8ac2f04b90bac42cbdbaff398b5012cfbc795688d2c1f550f4b454e22e1d7b'
CACHED=BASE/'evidence/v36_dev56_wrapper_cached_reproduction.json'
CACHED_PIN='7be33753d76b806375bd2b31c3b0e14a772fb5aea364027a896c352bceeac74c'
OUT=BASE/'evidence/v36_dev56_wrapper_uncached_result.json'
PREFIX='Additional synthetic context marker. '
SUFFIX=' Additional synthetic footer marker.'

def require(ok,msg):
    if not ok:raise ValueError(msg)

def packets():
    b=d52.PATH.read_bytes();require(sha(b)==PIN,'packet inventory pin')
    d=strict_json(b);require(d==d52.build(),'packet inventory replay')
    result=[]
    for p in d['packets']:
        raw=d52.at(p['path']);s=raw.decode('utf-8')
        require(sha(raw)==p['sha256'] and digest(s)==p['normalized_sha256'],'packet pin')
        require(bool(p['roots']),'root binding')
        result.append((p['path'],tuple(p['roots']),s))
    require(len(result)==9 and len(set(x[0] for x in result))==9,'packet roster')
    return tuple(result)

def complete_match(text,packet):
    # Match the entire normalized packet at whitespace boundaries, not approximate
    # semantic similarity, a substring of a token, or any partial fragment.
    return ' '+norm(packet)+' ' in ' '+norm(text)+' '

def contained(candidate,known):
    evaluate(candidate,{'blocks':[]})  # retain predecessor input validation
    matched={}
    for path,roots,text in known:
        fields=[k for k in ('source_text','template_skeleton') if complete_match(candidate[k],text)]
        if fields:matched[path]=dict(roots=list(roots),fields=fields)
    return matched

def compose(candidate,old,known):
    require(set(old)=={'excluded','direct_collisions','linked_collisions','independence_verified','admitted'},'prior result schema')
    require(old['independence_verified'] is False and old['admitted'] is False,'no admission policy')
    require(old['excluded'] is bool(old['direct_collisions'] or old['linked_collisions']),'prior collision consistency')
    matches=contained(candidate,known);extra={r for x in matches.values() for r in x['roots']}
    direct=set(old['direct_collisions'])|extra;linked=set(old['linked_collisions'])-direct
    result=dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
    return result,matches

def screen(candidate):
    from a017_nfirs_local_plan import screen_after
    old=screen_after(candidate);return compose(candidate,old,packets())[0]

def candidate():
    from seen_cache_dev55 import packet_candidate
    c=packet_candidate();c['source_text']=PREFIX+c['source_text']+SUFFIX
    return c

def run():
    from a017_nfirs_local_plan import screen_after
    from seen_cache_dev55 import fingerprint
    data=CACHED.read_bytes();require(sha(data)==CACHED_PIN,'cached comparison pin')
    rec=strict_json(data);c=candidate();require(digest(c['source_text'])==rec['candidate_normalized_sha256']['wrapped'],'same wrapped case')
    known=packets();old_cached=next(x['result'] for x in rec['outputs'] if x['case']=='wrapped')
    before=fingerprint();start=time.monotonic();old=screen_after(c);old_seconds=time.monotonic()-start
    start=time.monotonic();new,matches=compose(c,old,known);new_seconds=time.monotonic()-start
    after=fingerprint();require(before==after,'artifact drift')
    require(old==old_cached,'uncached prior differs from cached observation')
    require(not old['excluded'] and new['excluded'] and set(matches)=={'evidence/c46_scope_context/qwen_c46.txt'},'expected regression not reproduced')
    return dict(schema='v36_dev56_complete_packet_containment_v1',packet_inventory_sha256=PIN,cache_receipt_sha256=CACHED_PIN,candidate_normalized_sha256=digest(c['source_text']),before=before,after=after,old=old,new=new,matches=matches,old_uncached_seconds=old_seconds,containment_seconds=new_seconds,scientific_acceptance=False,independence_verified=False,admitted=False,model_training=False)
if __name__=='__main__':
    import json
    d=run();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),json.dumps(d,sort_keys=True),flush=True)
