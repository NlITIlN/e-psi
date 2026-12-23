"""Technical content snapshot after A014 and Dev37, not scientific readiness."""
from pathlib import Path
import subprocess
from b_runner_dev01 import canonical,sha
from technical_content_lock_dev33 import tree,SNAP as PREV
from readiness_dev35 import check
BASE=Path(__file__).parent
SNAP='a64d379b97b3c0c870fc11329247d504cf4692aa'
PATH=BASE/'evidence/v36_technical_checkpoint_dev38_2026-12-23.json'
PINS={
'evidence/v36_a014_bea_scope_annotation_2026-12-23.json':'01f56a620b0692eb7dcbf3b8a8df63a81f32da262e582601f75fae95d7f2ed64',
'evidence/v36_control_covariance_dev37_2026-12-23.json':'17e3d3c9e505bd11410512c3aeefbbf38588b8a87b123976bd01d9891c120184',
'docs/v36_methodology_evaluation_passport_dev37_a014_final.md':'de23d28a2b5e8254d762093b29403787acfb532bff72aff50fe3cd94b04fb8dd',
}
def git(*args):return subprocess.check_output(['git',*args],cwd=BASE)
def build():
    a,b=tree(PREV),tree(SNAP)
    if len(a)!=642 or len(b)!=677 or any(b.get(p)!=x for p,x in a.items()):
        raise ValueError('snapshot or preservation')
    req=('\n'.join(oid for _,oid in b.values())+'\n').encode()
    got=subprocess.run(['git','cat-file','--batch'],cwd=BASE,input=req,stdout=subprocess.PIPE,check=True).stdout
    pos=0;rows=[]
    for p,(mode,oid) in b.items():
        end=got.index(b'\n',pos);head=got[pos:end].decode().split()
        if len(head)!=3 or head[:2]!=[oid,'blob']:raise ValueError('blob header')
        n=int(head[2]);pos=end+1;raw=got[pos:pos+n]
        if len(raw)!=n or got[pos+n:pos+n+1]!=b'\n':raise ValueError('blob boundary')
        pos+=n+1;rows.append(dict(path=p,mode=mode,oid=oid,sha256=sha(raw),bytes=n,unchanged_from_dev33=p in a))
    if pos!=len(got):raise ValueError('trailing batch data')
    hashes={x['path']:x['sha256'] for x in rows}
    if {p:hashes[p] for p in PINS}!=PINS:raise ValueError('latest evidence pins')
    # Explicit project-session snapshot, not global statement about user work
    # or machine independence. False denotes a known unsatisfied requirement;
    # None denotes unverified, not a negative score.
    facts={
      'source_requirements_covered':False,'runner_reproducible':None,'technical_tests_complete':False,'artifact_lock_verified':True,
      'independent_families_verified':None,'source_rights_reviewed':None,'human_reference_established':False,'method_preregistered':None,
      'partition_frozen_before_variants':False,'calibration_protocol_fixed':None,'holdout_access_not_used':True,
      'historical_runner_recovered':False,'historical_runner_passed':None,
      'successor_explicitly_adopted':False,'successor_trace_equivalence_reviewed':None}
    assert not check(facts)['methodological_readiness_candidate']
    return dict(schema='methodology_technical_checkpoint_dev38_v1',snapshot=SNAP,
        tree=git('rev-parse',SNAP+'^{tree}').decode().strip(),previous_snapshot=PREV,
        unchanged_previous=len(a),artifact_count=len(b),new_artifacts=len(b)-len(a),
        artifact_bytes=sum(x['bytes'] for x in rows),artifacts=rows,latest_evidence=PINS,
        suite_count=578,suite_scope='isolated local unittest at snapshot, not historical T01-T22',
        known_roots=49,known_components=48,actual_readiness_evidence=facts,
        readiness=check(facts),scope='project-session development evidence only',
        scientific_partition_frozen=False,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['artifact_count'],d['artifact_bytes'],d['readiness'])