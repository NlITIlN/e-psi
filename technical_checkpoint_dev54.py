"""Finite technical tree lock after B50 and A017 prereg, not a scientific partition lock."""
from pathlib import Path
import subprocess
from b_runner_dev01 import canonical,sha
from technical_content_lock_dev33 import tree
from technical_checkpoint_dev38 import SNAP as PREV
from readiness_dev35 import check
BASE=Path(__file__).parent
SNAP='ac8c09213fae38c70b1c8221b81991712ec5cb93'
PATH=BASE/'evidence/v36_technical_checkpoint_dev54.json'
PINS={
'evidence/v36_b_prior_value_dev49_receipt.json':'afcd2529530b0aaca368d2ace3db68fb73abd88acb9a1f70af612b3863a79012',
'evidence/v36_b_reproduction_dev50_receipt.json':'20abfbd457b88b5ee5daaf33ebc6a4e44bd8ced6989f4ca765cbd436a628bcef',
'evidence/v36_c_blind_packet_seen_dev52.json':'da8ac2f04b90bac42cbdbaff398b5012cfbc795688d2c1f550f4b454e22e1d7b',
'evidence/v36_public_source_registry_dev53.json':'250ff7c224cbb60db7990ca430c197804e6d3b69ae854914ed1239b4ada4adaf',
'evidence/v36_a017_nfirs_source_candidate.json':'297a2d0cfc0aa4640947ca121292fd014501961c2eecdfec580f5fb838cf769f',
'evidence/v36_a017_nfirs_local_plan.json':'a920954155b2a54d44c8fe9d193feab6e21ffdc5a08c9988b756a06f6f807ae6'}
def require(x,msg):
    if not x:raise ValueError(msg)
def git(*a):return subprocess.check_output(['git',*a],cwd=BASE)
def build():
    a,b=tree(PREV),tree(SNAP)
    require(len(a)==677 and len(b)==915 and all(b.get(k)==v for k,v in a.items()),'snapshot preservation')
    req=('\n'.join(oid for _,oid in b.values())+'\n').encode()
    got=subprocess.run(['git','cat-file','--batch'],cwd=BASE,input=req,stdout=subprocess.PIPE,check=True).stdout
    pos=0;rows=[]
    for p,(mode,oid) in b.items():
        end=got.index(b'\n',pos);head=got[pos:end].decode().split()
        require(len(head)==3 and head[:2]==[oid,'blob'],'blob header')
        n=int(head[2]);pos=end+1;raw=got[pos:pos+n]
        require(len(raw)==n and got[pos+n:pos+n+1]==b'\n','blob boundary');pos+=n+1
        rows.append(dict(path=p,mode=mode,oid=oid,sha256=sha(raw),bytes=n,unchanged_from_dev38=p in a))
    require(pos==len(got),'trailing batch data')
    hashes={x['path']:x['sha256'] for x in rows}
    require({p:hashes[p] for p in PINS}==PINS,'evidence pins')
    facts=dict(source_requirements_covered=False,runner_reproducible=None,technical_tests_complete=False,artifact_lock_verified=True,
        independent_families_verified=None,source_rights_reviewed=False,human_reference_established=False,method_preregistered=None,
        partition_frozen_before_variants=False,calibration_protocol_fixed=None,holdout_access_not_used=True,
        historical_runner_recovered=False,historical_runner_passed=None,successor_explicitly_adopted=False,successor_trace_equivalence_reviewed=None)
    readiness=check(facts);require(not readiness['methodological_readiness_candidate'],'unexpected readiness')
    return dict(schema='v36_technical_checkpoint_dev54_v1',snapshot=SNAP,tree=git('rev-parse',SNAP+'^{tree}').decode().strip(),previous_snapshot=PREV,
        unchanged_previous=len(a),artifact_count=len(b),new_artifacts=len(b)-len(a),artifact_bytes=sum(x['bytes'] for x in rows),artifacts=rows,
        latest_evidence=PINS,latest_integrated_prior_suite=dict(count=699,scope='earlier integrated B48+C46 prereg state; not all Dev54 snapshot tests',log_sha256='d5e167a0f19ecd61153ddaabaace34fc8b47259cdd09829f0ca33a67be3fd1b7'),
        separate_verified_checks=dict(C46_actual_replay=1,B49=13,B50=7,Dev51=8,Dev52=4,Dev53=6,A017_prereg=5),
        B50=dict(same_host_repeat=120,raw_byte_equal=120,complete_pair_equal=60,technical_stops=0),
        public_sources=dict(prior_roots=21,raw_originals_rechecked=3,summary_only=18,permission_review_before_additional_use=6,scientific_admitted=0,new_A017_candidate_not_dispatched=True),
        actual_readiness_evidence=facts,readiness=readiness,scientific_partition_frozen=False,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['artifact_count'],d['unchanged_previous'],d['artifact_bytes'],d['readiness'])
