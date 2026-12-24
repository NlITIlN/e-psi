"""Dev127 reserve NLM already-seen source after actual current batch screen."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import nlm_authors_source_dev126 as n
import source_screen_dev122 as old
SCREEN=BASE/'evidence/v36_dev127_nlm_actual_screen.json'
PIN='e2b0c0d92e215559ea67effb812abdea59ee2d5e8f77c28fd3aebffd7cb28ea7'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN,'screen pin');d=strict_json(b);w=d['worker']
    require(d['candidate_sha256']==sha((BASE/'evidence/v36_dev126_nlm_source_candidate.json').read_bytes()),'candidate pin')
    require(w['before']==w['after'] and d['local_nlm_before']==d['local_nlm_after'] and len(d['local_nlm_before'])==5,'fingerprints')
    require(w['before']['tracked']['head']=='4e1e92f921525bf11a561ba16a1a28c76795cc21' and w['before']['tracked']['tracked_count']==1408,'actual scope')
    require([x['name'] for x in w['results']]==['nlm_candidate','treasury_known_control'],'cases')
    require(w['results'][0]['result']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'no-match not approval')
    require(w['results'][1]['result']['direct_collisions']==[old.t.ROOT] and w['results'][1]['result']['excluded'],'positive control')
    require(all(x['result']['admitted'] is False and x['result']['independence_verified'] is False for x in w['results']),'no admission')
    return d
def reservation():
    verify_screen();c=n.candidate()
    return dict(root=c['root'],group='nlm_source_only_seen',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids'])
def apply_reservation(candidate,prior):
    b=reservation();c=n.candidate()
    known=tuple((c['root']+':'+x,(c['root'],),c[x]) for x in ('source_text','template_skeleton'))
    z,_=compose(candidate,prior,known)
    direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':[b]})['collisions'])
    raw=candidate.get('source_snapshot_sha256','')
    require(type(raw) is str,'source hash')
    if raw.lower()==n.SOURCE_SHA:direct.add(n.ROOT)
    linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):return apply_reservation(candidate,old.screen(candidate))
def policy_exposure(candidate):
    urls={canonical_url(u) for u in candidate['source_urls']}
    return sorted(set(old.policy_exposure(candidate))|(urls&{canonical_url(n.POLICY),canonical_url('https://www.nlm.nih.gov/copyright.html')}))
