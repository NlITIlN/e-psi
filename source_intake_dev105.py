"""Dev105: prospective source-receipt screen, not a lawful-use decision or admission API."""
from pathlib import Path
import hashlib,json,re
from eval_exclusion_reference import canonical_url,norm
from readiness_dev35 import check,TECH,SCI,HIST,SUCCESSOR
from source_eligibility_manifest_dev104 import build,load
BASE=Path(__file__).resolve().parent
MANIFEST=BASE/'evidence/v36_dev104_source_eligibility_manifest.json'
MANIFEST_SHA='ca5846ae58dd88ed4b3683fb7a3c4fe2a3a951ae91ad65d060617b0af5af8cff'
REQUIRED=('material_specific_rights','lineage_review','independent_sampling_design','human_reference_protocol','method_preregistration','partition_frozen_before_variants','calibration_protocol_fixed')
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def valid_hash(s):
    return type(s) is str and re.fullmatch('[0-9a-f]{64}',s) is not None
def require(ok,msg):
    if not ok:raise ValueError(msg)
def manifest():
    b=MANIFEST.read_bytes()
    require(hashlib.sha256(b).hexdigest()==MANIFEST_SHA,'manifest digest mismatch')
    m=json.loads(b)
    require(m==build(),'manifest replay mismatch')
    return m
def source_index(m):
    """Only captured original content digests; policy-document digests are NOT source digests."""
    names={}; urls={}; hashes={}
    def add(idx,key,r):idx.setdefault(key,set()).add(r)
    for row in m['rows']:
        root=row['root']; add(names,norm(root),root)
        for u in row['urls']:add(urls,canonical_url(u),root)
        for receipt in row['original_records']:add(hashes,receipt['sha256'],root)
        current=row['current_corroboration']
        if current and 'snapshots' in current:
            release=current['snapshots']['release']
            add(hashes,release['sha256'],root)
            add(urls,canonical_url(release['requested_url']),root)
    return names,urls,hashes
def policy_exposure_index(m):
    """Separate prior policy exposure from underlying source identity/lineage."""
    urls=set()
    hashes=set()
    for row in m['rows']:
        urls.update(canonical_url(u) for u in row['rights_policy_urls'])
        if row['policy_review']:urls.add(canonical_url(row['policy_review']['policy']))
        current=row['current_corroboration']
        if current and 'snapshots' in current:
            for role,snapshot in current['snapshots'].items():
                if role!='release':
                    urls.add(canonical_url(snapshot['requested_url']))
                    hashes.add(snapshot['sha256'])
    rights=load()['v36_dev97_nara_source_candidate']['rights']
    urls.add(canonical_url(rights['policy']))
    hashes.add(rights['sha256'])
    return urls,hashes

def freeze(root,urls,source_sha256,version,locator,related_roots,*,synthetic=True):
    """Only prospective diagnostic declarations; never an unseen source assertion."""
    require(type(root) is str and root.strip()==root and root,'root')
    require(type(urls) in (tuple,list) and len(urls)>0 and all(type(u) is str for u in urls),'source URLs')
    require(source_sha256 is None or valid_hash(source_sha256),'source digest')
    require(all(v is None or type(v) is str and v.strip()==v and v for v in (version,locator)),'version / locator')
    require(type(related_roots) in (tuple,list) and all(type(v) is str and v.strip()==v and v for v in related_roots),'related roots')
    require(synthetic is True,'diagnostic only: real admission is out of scope')
    return dict(schema='v36_dev105_prospective_synthetic_source_v1',registry_sha256=MANIFEST_SHA,
        root=norm(root),urls=sorted(set(canonical_url(u) for u in urls)),source_sha256=source_sha256,
        version=version,locator=locator,related_roots=sorted(set(norm(x) for x in related_roots)),synthetic=True)
def claim(scope,status,basis=None):
    require(status is None or status is True or status is False,'strict tri-state')
    require((status is None and basis is None) or (status is not None and valid_hash(basis)),'review basis')
    return dict(scope_sha256=digest(scope),status=status,basis_sha256=basis)
def assess(scope,expected_scope_sha256,reviews,m):
    fields={'schema','registry_sha256','root','urls','source_sha256','version','locator','related_roots','synthetic'}
    require(type(scope) is dict and set(scope)==fields,'scope roster')
    frozen=freeze(scope['root'],scope['urls'],scope['source_sha256'],scope['version'],scope['locator'],scope['related_roots'],synthetic=scope['synthetic'])
    require(scope==frozen and expected_scope_sha256==digest(scope),'scope mismatch')
    require(type(reviews) is dict and set(reviews)==set(REQUIRED),'review roster')
    require(m==manifest(),'actual manifest required')
    names,urls,hashes=source_index(m)
    hits={'root':sorted(names.get(scope['root'],set())),
          'url':sorted(set().union(*(urls.get(u,set()) for u in scope['urls']))),
          'source_sha256':sorted(hashes.get(scope['source_sha256'],set())),
          'declared_relation':sorted(set().union(*(names.get(r,set()) for r in scope['related_roots'])))}
    policy_urls,policy_hashes=policy_exposure_index(m)
    policy_hits={'urls':sorted(set(scope['urls']) & policy_urls),'hash':scope['source_sha256'] in policy_hashes}
    blocked=[];unknown=[]
    if any(hits.values()):blocked.append('known_seen_or_linked_source')
    if policy_hits['urls'] or policy_hits['hash']:blocked.append('prior_policy_exposure_separate_from_lineage')
    if scope['source_sha256'] is None:unknown.append('original_digest_missing')
    if scope['version'] is None:unknown.append('version_missing')
    if scope['locator'] is None:unknown.append('locator_missing')
    for k in REQUIRED:
        v=reviews[k]
        require(type(v) is dict and set(v)=={'scope_sha256','status','basis_sha256'},'review fields')
        require(v==claim(scope,v['status'],v['basis_sha256']),'stale review')
        if v['status'] is False:blocked.append(k)
        if v['status'] is None:unknown.append(k)
    # Even all-positive declarations are unauthenticated, not a clearance or independent unit.
    unknown.append('authenticated_external_review_and_real_design_absent')
    return dict(scope_sha256=expected_scope_sha256,known_collision=bool(any(hits.values())),collision_reasons=hits,policy_exposure=policy_hits,
        status='blocked' if blocked else 'unverified',failed=blocked,unverified=unknown,
        claims_authenticated=False,independence_verified=False,legal_clearance=False,human_reference=False,
        scientific_admission=False,scientific_acceptance=False,independent_unit_id=None,
        nominal_n=None,calibration_access=False,holdout_access=False,model_training=False)
def current_readiness(m):
    require(m==manifest(),'actual manifest required')
    rows=m['rows']
    admitted=[r for r in rows if r['scientific_admission']]
    require(not admitted,'unexpected actual scientific admission')
    e={k:None for k in TECH+SCI+HIST+SUCCESSOR}
    # These are actual absent prerequisites for the current prospective corpus.
    e.update(independent_families_verified=False,source_rights_reviewed=False,human_reference_established=False)
    return dict(actual_registry_sha256=MANIFEST_SHA,seen_records=len(rows),scientific_admitted_n=0,
        evidence=e,dev35=check(e),nominal_n=None,
        scope='actual known-source inventory only; other readiness evidence not resolved here')
def report():
    m=manifest();names,urls,hashes=source_index(m);policy_urls,policy_hashes=policy_exposure_index(m)
    return dict(schema='v36_dev105_source_screen_reference_v1',current=current_readiness(m),
        index_counts={'root_keys':len(names),'canonical_url_keys':len(urls),'known_source_hash_keys':len(hashes),'known_policy_url_keys':len(policy_urls),'known_policy_hash_keys':len(policy_hashes)},
        hash_to_root={h:sorted(r) for h,r in sorted(hashes.items())},full_historical_screen_still_required=True,
        no_collision_is_not_independence=True,policy_snapshot_digests_not_source_aliases=True,prior_policy_exposure_blocks_separately=True,
        admitted_n=0,nominal_n=None,scientific_acceptance=False,model_training=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2,ensure_ascii=True))
