"""Dev69 prospective known-seen exposure for the full-model solver packet."""
from pathlib import Path
import re
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import evaluate,digest
from c_blind_packet_containment_dev56 import compose
BASE=Path(__file__).parent
ROOT='dev67_full_solver_exposed'
DIR=BASE/'evidence/v36_dev67_full_model'
PIN='77c3c020a49d7580fa1841f8e99e839baba1023c18f155691e94f60bb9095c64'
OUT=BASE/'evidence/v36_dev69_full_solver_seen_manifest.json'
IDS=('K7M4','R2T9','H6Q1','J8V3','P4D8','N5B2','W1L7','F3C6','S9A5','T6E2')
def require(c,m):
 if not c:raise ValueError(m)
def material():
 b=(DIR/'receipt.json').read_bytes();require(sha(b)==PIN,'solver receipt pin');r=strict_json(b);require(r['submitted_once'] is True and r['received']==10 and r['scientific_acceptance'] is False,'solver receipt scope')
 q=(DIR/'blind_packet.txt').read_bytes();a=(DIR/'deepseek_response.md').read_bytes();require(sha(q)==r['files']['blind_packet.txt'] and sha(a)==r['files']['deepseek_response.md'],'packet/answer pin')
 full=q.decode();resp=a.decode();qitems={};aitems={}
 for x in full.split('\n\n')[1:]:
  i,t=x.strip().split(' — ',1);require(i in IDS and i not in qitems,'question census');qitems[i]=t
 for x in resp.split('## ')[1:]:
  i,t=x.split('\n',1);require(i in IDS and i not in aitems,'answer census');aitems[i]=t.strip()
 require(tuple(qitems)==tuple(aitems)==IDS,'ordered all cases')
 known=[('packet',(ROOT,),full),('answer',(ROOT,),resp)]
 for i in IDS:known.extend([(i+':question',(ROOT,),i+' — '+qitems[i]),(i+':question_no_id',(ROOT,),qitems[i]),(i+':answer',(ROOT,),aitems[i])])
 return r,tuple(known)
def build():
 r,known=material();return dict(schema='v36_dev69_full_solver_seen_v1',receipt_sha256=PIN,root=ROOT,aliases=list(IDS),template_ids=['dev67_full_solver_packet_v1'],entries=[dict(label=k,normalized_sha256=digest(s)) for k,_,s in known],scope='full exact normalized packet or item/answer containment; no semantic/paraphrase proof',scientific_acceptance=False,independence_verified=False,admitted=False)
def verify():
 d=strict_json(OUT.read_bytes());require(d==build(),'manifest replay');return d
def add(candidate,prior):
 d=verify();_,known=material();z,m=compose(candidate,prior,known)
 # Root, item IDs, template ID are exact denylist evidence; no claim of independence for other items.
 block=dict(root=ROOT,aliases=d['aliases'],urls=[],normalized_content_sha256=[x['normalized_sha256'] for x in d['entries']],templates=d['template_ids'])
 e=evaluate(candidate,{'blocks':[block]});direct=set(z['direct_collisions'])|set(e['collisions']);linked=set(z['linked_collisions'])-direct
 return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False),m

def screen(candidate):
 from c_blind_packet_containment_dev56 import screen as prior_screen
 return add(candidate,prior_screen(candidate))[0]
if __name__=='__main__':
 b=canonical(build());OUT.open('xb').write(b);print(sha(b))