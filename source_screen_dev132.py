"""Dev132 reserve FDA actual source and two discovery-only exposures; no admission."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import fda_activity_source_dev130 as f
import source_screen_dev127 as old
SCREEN=BASE/'evidence/v36_dev131_fda_actual_screen.json'
PIN='a780993e43bbb3bf16187ef0a5b8d7c21975f8b9f7e8b1fd82d4c6f63d9af92d'
RETRIEVAL=BASE/'evidence/v36_dev130_source_batch_retrieval.json'
RETRIEVAL_PIN='3dd640752e1b8e54479d79a50321ee17814153bcca50911f19cea0691ea6e6e7'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN,'screen pin');d=strict_json(b);w=d['worker']
    cp=BASE/'evidence/v36_dev130_fda_source_candidate.json'
    require(d['candidate_sha256']==sha(cp.read_bytes()) and strict_json(cp.read_bytes())['candidate']==f.candidate(),'candidate pin')
    require(w['before']==w['after'] and len(w['before']['external'])==18,'fingerprints')
    require(w['before']['tracked']['head']=='c5253e6ff7e8c839d67654eabbbfaf1afb5120a6' and w['before']['tracked']['tracked_count']==1423,'actual scope')
    require([x['name'] for x in w['results']]==['fda_candidate','nlm_known_control','treasury_known_control','c46_known_control','unknown_control'],'case order')
    z={r['name']:r['result'] for r in w['results']}
    no=dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[])
    require(z['fda_candidate']==z['unknown_control']==no,'no match not admission')
    for name,root in [('nlm_known_control',old.n.ROOT),('treasury_known_control',old.old.t.ROOT),('c46_known_control','fictional_filter_crack_c46')]:
        require(z[name]['direct_collisions']==[root] and z[name]['excluded'],'control missing')
    require(all(x['admitted'] is False and x['independence_verified'] is False for x in z.values()),'no admission')
    return d
def exposures():
    b=(BASE/f.PREREG).read_bytes();require(sha(b)==f.PREREG_PIN,'discovery pin');p=strict_json(b)
    r=RETRIEVAL.read_bytes();require(sha(r)==RETRIEVAL_PIN,'retrieval pin');d=strict_json(r)
    require(all('HTTPError 404' in d[k]['error'] for k in ('ftc_hsr_fy_candidate_20261224.csv','ftc_hsr_fy_dictionary_20261224.csv','ftc_website_policy_20261224.html')),'FTC failure record')
    ft=p['candidates'][1];u=p['discovery_only_exclusions'][0]
    return [dict(root=ft['root'],group='discovery_only_unverified',aliases=['FTC HSR Transactions Filings and Second Requests by Fiscal Year'],urls=[canonical_url(ft[k]) for k in ('source_url','dictionary_url')],normalized_content_sha256=[],templates=[]),
        dict(root=u['root'],group='discovery_only_unverified',aliases=['USPS FY2025 FY2026 results publication vintages'],urls=[canonical_url(x) for x in u['source_urls']],normalized_content_sha256=[],templates=[])]
def reservation():
    verify_screen();c=f.candidate()
    return dict(root=c['root'],group='fda_source_only_seen',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids'])
def apply_reservations(candidate,prior):
    b=reservation();c=f.candidate()
    known=tuple((c['root']+':'+x,(c['root'],),c[x]) for x in ('source_text','template_skeleton'))
    z,_=compose(candidate,prior,known)
    direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':[b]+exposures()})['collisions'])
    raw=candidate.get('source_snapshot_sha256','')
    require(type(raw) is str,'source hash')
    if raw.lower()==f.SOURCE_SHA:direct.add(f.ROOT)
    linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):return apply_reservations(candidate,old.screen(candidate))
def policy_exposure(candidate):
    urls={canonical_url(u) for u in candidate['source_urls']}
    extra={canonical_url(x) for x in (f.POLICY,'https://www.ftc.gov/policy-notices/website-policy','https://about.usps.com/termsofuse.htm','https://www.archives.gov/global-pages/privacy.html')}
    return sorted(set(old.policy_exposure(candidate))|(urls&extra))
