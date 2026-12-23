"""Prospective audit-only cache for deterministic immutable verification calls.

Never replaces a historical screen, never survives a process or artifact change.
Calls original validators once each; returns deep copies to prevent mutation.
"""
import copy,inspect,sys,time,subprocess
from pathlib import Path
from contextlib import contextmanager
from b_runner_dev01 import canonical,sha,strict_json
import c_blind_packet_seen_dev52 as d52
BASE=Path(__file__).parent
EXTERNAL=BASE.parent/'usgs_mcs2025_lithium_candidate.pdf'
NAMES={
 'eval_exclusion_extension_dev06':('verify',),
 'seen_content_delta_dev07':('verify',),
 'seen_content_delta_dev11':('verify',),
 'a011_source_snapshot':('verify',),
 'a011_local_plan':('load',),
 'a011_seen_prompt_delta':('verify',),
 'a012_atomic_prereg':('verify','verify_candidate'),
 'a013_bts_source_intake':('verify',),
 'a013_local_plan':('load','seen_verify'),
 'a014_bea_source_intake':('verify',),
 'a014_local_plan':('load','seen_verify'),
 'a015_gap_atomic_candidate':('verify',),
 'b_seed_covariance_dev39_plan':('load',),
 'b_factor_dev42_plan':('load',),
 'a016_witness_atomic_candidate':('verify',),
 'c44_live_plan':('load',),
 'c45_scope_atomic_plan':('seen',),
 'c46_scope_context_plan':('seen',),
}
def require(x,msg):
    if not x:raise ValueError(msg)
def git(*a):return subprocess.check_output(['git',*a],cwd=BASE)
def fingerprint():
    names=git('ls-files','-z').decode('utf-8').split('\0')
    files=[(p,sha((BASE/p).read_bytes())) for p in names if p]
    require(len({x[0] for x in files})==len(files),'tracked roster')
    return dict(head=git('rev-parse','HEAD').decode().strip(),tracked_count=len(files),
        worktree_sha256=sha(canonical(files)),external_source_sha256=sha(EXTERNAL.read_bytes()))
@contextmanager
def cached_validators():
    originals={}; stats={}; patched=[]
    # Load exact dependency graph first so aliases imported via from-import also
    # refer to the same original functions and can be wrapped by identity.
    import importlib
    importlib.import_module('b_prior_value_dev49_plan')
    for mod,names in NAMES.items():
        m=importlib.import_module(mod)
        for n in names:
            fn=getattr(m,n)
            require(not inspect.signature(fn).parameters,'only no-argument validators')
            require(fn not in originals,'duplicate validator object')
            k=mod+'.'+n;stats[k]=dict(computed=0,hits=0)
            def wrap(f,key):
                cache=[]
                def call():
                    if not cache:
                        result=f();cache.append(copy.deepcopy(result));stats[key]['computed']+=1
                    else:stats[key]['hits']+=1
                    return copy.deepcopy(cache[0])
                return call
            originals[fn]=wrap(fn,k)
    for m in tuple(sys.modules.values()):
        p=getattr(m,'__file__',None)
        if not isinstance(p,str) or Path(p).parent.resolve()!=BASE.resolve():continue
        for n,v in tuple(vars(m).items()):
            if inspect.isfunction(v) and v in originals:
                patched.append((m,n,v));setattr(m,n,originals[v])
    try:yield stats
    finally:
        for m,n,v in reversed(patched):setattr(m,n,v)
def audit(candidates):
    before=fingerprint();out=[];t=time.monotonic()
    with cached_validators() as stats:
        for name,c in candidates:
            start=time.monotonic();z=d52.screen(c);out.append(dict(case=name,result=z,seconds=time.monotonic()-start))
    after=fingerprint();require(before==after,'artifact changed during cached verification')
    return dict(before=before,after=after,outputs=out,validators=stats,total_seconds=time.monotonic()-t,
        scope='prospective same-process audit cache, exact fingerprint before/after, no scientific admission',independence_verified=False,admitted=False)
def packet_candidate():
    p='evidence/c46_scope_context/qwen_c46.txt';return dict(root='unknown_external_root',aliases=[],source_urls=[],source_text=d52.at(p).decode(),template_ids=['unrelated_template'],template_skeleton='unrelated skeleton',lineage_reviewed=True)
def unknown():
    return dict(root='uncatalogued_fixture_dev55',aliases=[],source_urls=[],source_text='An unrelated string, never a proof of independence.',template_ids=['uncatalogued_template_dev55'],template_skeleton='unknown structure dev55',lineage_reviewed=True)
if __name__=='__main__':
    from a017_nfirs_source_candidate import candidate
    src=BASE/'evidence/v36_c_blind_packet_seen_dev52_full_chain.json';r=strict_json(src.read_bytes())
    d=audit([('c46_whole_packet',packet_candidate()),('unknown',unknown()),('a017',candidate())])
    require(d['outputs'][0]['result']==r['new'],'recorded full chain discrepancy')
    require(d['outputs'][1]['result']['admitted'] is False,'unknown not admitted')
    p=BASE/'evidence/v36_a017_nfirs_prior_screen.json'
    if p.exists():
        a=strict_json(p.read_bytes());expected={k:a[k] for k in ('excluded','direct_collisions','linked_collisions','independence_verified','admitted')}
        require(d['outputs'][2]['result']==expected,'A017 full-chain discrepancy')
        d['a017_uncached_comparison']=True
    else:d['a017_uncached_comparison']=None
    d['dev52_uncached_receipt_sha256']=sha(src.read_bytes())
    out=BASE/'evidence/v36_seen_cache_dev55_audit.json';out.open('xb').write(canonical(d));print(sha(out.read_bytes()),d['outputs'],d['total_seconds'],sum(x['hits'] for x in d['validators'].values()))
