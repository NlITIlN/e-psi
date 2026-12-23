"""Run one full old/new exclusion chain once; capture the actual old result inside composite."""
import json,time
from pathlib import Path
from unittest.mock import patch
import b_prior_value_dev49_plan as b49
import c_blind_packet_seen_dev52 as d52
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
OUT=BASE/'evidence/v36_c_blind_packet_seen_dev52_full_chain.json'
def run():
    d=strict_json(d52.PATH.read_bytes());p=next(x for x in d['packets'] if x['path']=='evidence/c46_scope_context/qwen_c46.txt')
    c=dict(root='unknown_external_root',aliases=[],source_urls=[],source_text=d52.at(p['path']).decode(),template_ids=['unrelated_template'],template_skeleton='unrelated skeleton',lineage_reviewed=True)
    capture=[];orig=b49.screen_b49
    def call(candidate):
        x=orig(candidate);capture.append(x);return x
    t=time.monotonic()
    with patch.object(b49,'screen_b49',side_effect=call):new=d52.screen(c)
    if len(capture)!=1 or not new['excluded'] or not set(p['roots'])<=set(new['direct_collisions']):raise ValueError('full chain result')
    result=dict(snapshot=d52.SNAP,packet_path=p['path'],packet_sha256=p['sha256'],packet_inventory_sha256=sha(d52.PATH.read_bytes()),
                old=capture[0],new=new,seconds=time.monotonic()-t,independence_verified=False,admitted=False)
    return result
if __name__=='__main__':
    d=run();OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),json.dumps(d,sort_keys=True),flush=True)
