"""Dev77: unified prospective exclusion with exact complete-prompt containment.
This is known-artifact coverage, not scientific independence or admission.
"""
from pathlib import Path
from b_runner_dev01 import sha,strict_json
from eval_exclusion_reference import evaluate
from c_blind_packet_containment_dev56 import compose
import a017_nfirs_local_plan as a17
import a018_nces_local_plan as a18
import a019_loc_bilingual_local_plan as a19
import b_rational_stages_dev76_plan as b76
from a017_nfirs_source_candidate import candidate as candidate17
from a018_nces_source_candidate import candidate as candidate18
from a019_loc_bilingual_source_intake import verify_receipts
BASE=Path(__file__).parent
PINS={
 'A017':(a17.path('seen_delta'),'c2f01270bb6bf53ae7674b2d4bd725257958fea2a7d25c13cbd28c22b06bc1c5'),
 'A018':(a18.path('seen_delta'),'c9439acee77397b239d90d2eaec415f8dacbf8b5db839b6459ec4c7f3d19957d'),
 'A019':(a19.path('seen_reservation'),'77f196e51dfc77aadf5b6d5d6bb6c8371f47568bd5226ed3af32cae617c0aadf'),
 'B76':(b76.path('seen_reservation'),'0483bd42cb3b2f4006f4ccffbcdbdb8f8074798d044211cd8573bb6d32c3935e'),
}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_deltas():
    result={}
    for name,(path,pin) in PINS.items():
        raw=path.read_bytes();require(sha(raw)==pin,'delta pin '+name)
        result[name]=strict_json(raw)
    require(result['A017']==a17.seen_build() and result['A018']==a18.seen_build(),'A017/A018 replay')
    p,k,m,s=a19.load();require(result['A019']==s,'A019 replay')
    p,k,m,s=b76.load();require(result['B76']==s,'B76 replay')
    return result
def add_reservations(candidate,prior):
    d=verify_deltas();source,screen=verify_receipts()
    rows={'A017':a17.load()[0],'A018':a18.load()[0],'A019':a19.load()[0],'B76':b76.load()[0]}
    roots={'A017':a17.ROOT,'A018':a18.ROOT,'A019':a19.ROOT,'B76':b76.ROOT}
    summaries={'A017':candidate17(),'A018':candidate18(),'A019':screen['candidate']}
    known=[]
    for name,roster in rows.items():
        for r in roster:known.append((name+':'+r['dispatch_id'],(roots[name],),r['payload']['messages'][0]['content']))
    # Complete source summaries too, not arbitrary fragments or approximate paraphrases.
    for name,c in summaries.items():known.append((name+':summary',(roots[name],),c['source_text']))
    require(len(known)==69 and len({x[0] for x in known})==len(known),'known roster')
    z,matches=compose(candidate,prior,tuple(known))
    hit=set()
    for name,delta in d.items():hit.update(evaluate(candidate,{'blocks':delta['blocks']})['collisions'])
    source_hash=candidate.get('source_snapshot_sha256','')
    require(isinstance(source_hash,str),'source snapshot type')
    source_hash=source_hash.lower()
    if source_hash==a17.RAW_SHA:hit.add(a17.ROOT)
    if source_hash==a18.RAW_SHA:hit.add(a18.ROOT)
    if source_hash in d['A019']['source_snapshot_sha256s']:hit.add(a19.ROOT)
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):
    # A017 already in predecessor; repetition here deliberately supplies containment, not another independent root.
    from b_minimum_gate_14b_dev75_plan import screen as prior_screen
    evaluate(candidate,{'blocks':[]})
    return add_reservations(candidate,prior_screen(candidate))
