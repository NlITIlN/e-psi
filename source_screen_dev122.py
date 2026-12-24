"""Dev122 append-only seen Treasury reservation; no admission."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import treasury_mts_source_dev120 as t
import source_screen_dev97 as old
SCREEN=BASE/'evidence/v36_dev121_treasury_actual_screen.json'
RAW=BASE/'evidence/v36_dev121_treasury_screen_raw_execution.json'
PIN='dd25e1424b3a3c8fbe51fa9673150c52eb34c9c2602086afa2001d9a66227d26'
RAW_PIN='8389ba801892fc5469637a3f21939ceb23f84137dba1c9abf0d3311b3c95770a'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    import base64
    b=SCREEN.read_bytes();raw=RAW.read_bytes()
    require(sha(b)==PIN and sha(raw)==RAW_PIN,'actual screen pins')
    d=strict_json(b);r=strict_json(raw)
    require(d['candidate_sha256']==sha((BASE/'evidence/v36_dev120_treasury_source_candidate.json').read_bytes()),'source candidate pin')
    require(d['before']==d['after'] and d['before']['head']==d['tested_head']=='9188c2c4c6d33046115f20e20c59be5db464b68c' and d['before']['tracked_count']==1390 and d['elapsed_seconds']>0,'actual screen scope')
    require(d['prior_result']==dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[]),'historical no-match not admission')
    require(r['result_sha256']==PIN and r['exit_code']==0,'raw binding')
    for key in ('stdout','stderr','exit_file','script','wrapper'):
        item=r[key];v=base64.b64decode(item['base64'],validate=True)
        require(len(v)==item['bytes'] and sha(v)==item['sha256'],'raw envelope '+key)
    require(strict_json(base64.b64decode(r['stdout']['base64']))==d and base64.b64decode(r['stderr']['base64'])==b'' and base64.b64decode(r['exit_file']['base64'])==b'0','raw execution match')
    return d
def reservation():
    verify_screen();c=t.candidate()
    return dict(root=c['root'],group='treasury_source_only_seen',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids'])
def apply_reservation(candidate,prior):
    b=reservation();c=t.candidate()
    known=tuple((c['root']+':'+x,(c['root'],),c[x]) for x in ('source_text','template_skeleton'))
    z,_=compose(candidate,prior,known)
    direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':[b]})['collisions'])
    raw=candidate.get('source_snapshot_sha256','')
    require(type(raw) is str,'source hash')
    if raw.lower()==t.PDF_SHA:direct.add(t.ROOT)
    linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):
    return apply_reservation(candidate,old.screen(candidate))
def policy_exposure(candidate):
    """Separate source-use/policy signal; NOT a family merge."""
    urls={canonical_url(u) for u in candidate['source_urls']}
    return sorted(urls & {canonical_url('https://fiscaldata.treasury.gov/api-documentation/'),canonical_url('https://fiscaldata.treasury.gov/data/about-us/901-1%20Open%20Data%20Policy.pdf')})
