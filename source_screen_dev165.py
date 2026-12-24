"""Append-only two European aggregate source reservations, no admission."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import source_screen_dev161 as old
import seen_cache_batch_dev164 as actual
from european_aggregate_intake_dev163 import PINS
SCREEN=BASE/'evidence/v36_dev164_european_actual_screen.json';PIN='2a7fba31d0f0de1123b4bcba15f4be79c2dc9ccb29a3fdaf63ffa00bbe0de511'
SCOPE=BASE/'docs/v36_dev162_source_scope.md';SCOPE_PIN='1811dde9fcf2f4482a34af06b28a85848d9c8016e3541cea1fffd45f082c72ec'
NO=dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[])
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN and sha(SCOPE.read_bytes())==SCOPE_PIN,'screen/scope pin');d=strict_json(b);w=d['worker'];require(d['candidates']==actual.candidates() and d['candidate_receipt_sha256']==actual.PIN,'candidate binding')
    require(w['before']==w['after'] and len(w['before']['external'])==37,'fingerprints');require(w['before']['tracked']['head']=='887b2e7ff378e77966967eda8695262177f7708c' and w['before']['tracked']['tracked_count']==1543,'actual scope');require(w['worker_sha256']==sha(actual.SELF.read_bytes()),'worker sha')
    names=['dft_candidate','eurostat_candidate','ncua_known_control','blm_known_control','gao_discovery_control','unknown_control'];require([r['name'] for r in w['results']]==names,'case order');z={r['name']:r['result'] for r in w['results']}
    require(z[names[0]]==z[names[1]]==z[names[-1]]==NO,'no match not admission')
    for name,root in zip(names[2:5],('ncua_credit_union_call_report_quarterly_series','blm_wild_horse_burro_program_statistics_series','gao_agency_performance_accountability_series'),strict=True):require(root in z[name]['direct_collisions'] and z[name]['excluded'],'known control')
    require(len(w['stats'])==21 and all(x['computed']==1 for x in w['stats'].values()),'fresh worker verification');return d

def reservations():
    d=verify_screen();out=[]
    for c in d['candidates']:
        if c['root'].startswith('uk_dft'):
            base='https://www.gov.uk/government/statistics/road-traffic-estimates-in-great-britain-2025/';extra=[base+'road-traffic-estimates-in-great-britain-2025-traffic-in-great-britain-by-vehicle-type',base+'road-traffic-estimates-in-great-britain-2025-traffic-in-great-britain-by-road-type','https://www.gov.uk/government/statistics/provisional-road-traffic-estimates-great-britain-july-2025-to-june-2026','https://www.gov.uk/government/statistics/road-lengths-in-great-britain-2025/road-lengths-in-great-britain-2025--2']
        else:
            base='https://ec.europa.eu/eurostat/databrowser/view/';extra=[base+x+'/default/table?lang=en' for x in ('ENV_WASMUN__custom_3762486','ENV_WASMUN__custom_9954014','ENV_WASMUN__custom_1455932','env_wasmun__custom_12954295','env_wasmun__custom_17075230','env_wasmun__custom_15517584','ENV_WASMUN__custom_2498631','env_wasmun__custom_10989636','ENV_WASMUN__custom_5399370','cei_pc031__custom_11098054')]+['https://doi.org/10.2908/env_wasmun']
        out.append(dict(root=c['root'],group='european_source_only_seen',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']+extra],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids']))
    return out

def apply_reservations(candidate,prior):
    d=verify_screen();c=d['candidates'];known=tuple((a['root']+':'+x,(a['root'],),a[x]) for a in c for x in ('source_text','template_skeleton'));z,_=compose(candidate,prior,known)
    direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':reservations()})['collisions']);raw=candidate.get('source_snapshot_sha256','');require(type(raw) is str,'source hash')
    if raw.lower()==PINS['dft_road_traffic_2025_candidate_20261224.html']:direct.add(c[0]['root'])
    if raw.lower()==PINS['eurostat_municipal_waste_2024_candidate_20261224.html']:direct.add(c[1]['root'])
    linked=set(z['linked_collisions'])-direct;return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(candidate):return apply_reservations(candidate,old.screen(candidate))
def policy_exposure(candidate):
    urls={canonical_url(u) for u in candidate['source_urls']};extra={canonical_url(u) for u in ('https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3','https://ec.europa.eu/eurostat/help/copyright-notice')}
    return sorted(set(old.policy_exposure(candidate))|(urls&extra))
