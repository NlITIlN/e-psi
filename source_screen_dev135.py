"""Dev135 verified FTC upgrade of an existing discovery-only reservation."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import ftc_hsr_source_dev133 as f
import source_screen_dev132 as old
SCREEN=BASE/'evidence/v36_dev134_ftc_actual_screen.json'
PIN='680df4818e16eea554fe59a04d49dd90545dba2d54c504267f643f68c120566e'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN,'screen pin');d=strict_json(b);w=d['worker']
    cp=BASE/'evidence/v36_dev133_ftc_source_candidate.json'
    require(d['candidate_sha256']==sha(cp.read_bytes()) and strict_json(cp.read_bytes())['candidate']==f.candidate(),'candidate pin')
    require(w['before']==w['after'] and len(w['before']['external'])==22,'fingerprints')
    require(w['before']['tracked']['head']=='a5d9ee22e83603fe89b000c418f2d0c1f4b2a699' and w['before']['tracked']['tracked_count']==1433,'actual scope')
    require([r['name'] for r in w['results']]==['ftc_source_upgrade','fda_known_control','nlm_known_control','treasury_known_control','unknown_control'],'case order')
    z={r['name']:r['result'] for r in w['results']}
    for name,root in [('ftc_source_upgrade',f.ROOT),('fda_known_control',old.f.ROOT),('nlm_known_control',old.old.n.ROOT),('treasury_known_control',old.old.old.t.ROOT)]:
        require(z[name]==dict(admitted=False,direct_collisions=[root],excluded=True,independence_verified=False,linked_collisions=[]),'control missing')
    require(z['unknown_control']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'unknown not admitted')
    require(any(x['root']==f.ROOT and x['group']=='discovery_only_unverified' for x in old.exposures()),'existing discovery root')
    return d
def reservation():
    verify_screen();c=f.candidate()
    return dict(root=c['root'],group='ftc_source_only_seen_verified_upgrade',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids'])
def apply_reservation(candidate,prior):
    b=reservation();c=f.candidate()
    known=tuple((c['root']+':'+x,(c['root'],),c[x]) for x in ('source_text','template_skeleton'))
    z,_=compose(candidate,prior,known)
    direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':[b]})['collisions'])
    raw=candidate.get('source_snapshot_sha256','')
    require(type(raw) is str,'source hash')
    if raw.lower() in (f.SOURCE_SHA,f.DICT_SHA):direct.add(f.ROOT)
    linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):return apply_reservation(candidate,old.screen(candidate))
def policy_exposure(candidate):return old.policy_exposure(candidate)
