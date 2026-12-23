"""Versioned technical artifact lock, not a scientific method-development partition freeze."""
from pathlib import Path
import subprocess
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SNAP="7e6039c461197cbe71baaa3e6eefd1f5e4599138"
PREV="573fb73e9ed7cc5045f8d25610563b0e083ce6c3"
PATH=BASE/'evidence/v36_technical_content_lock_dev33_2026-12-23.json'
def git(*args):
    return subprocess.check_output(['git',*args],cwd=BASE)
def tree(snap):
    rows={}
    for rec in git('ls-tree','-r','-z','--full-tree',snap).split(b'\0'):
        if not rec:continue
        h,name=rec.split(b'\t',1);mode,kind,oid=h.decode().split();p=name.decode('utf8')
        if kind!='blob' or mode not in ('100644','100755') or p in rows:raise ValueError('tree roster')
        if any(s in p.casefold() for s in ('holdout','calibration')) and not p.endswith('.py'):
            raise ValueError('potential non-development data')
        rows[p]=(mode,oid)
    return rows
def build():
    a,b=tree(PREV),tree(SNAP)
    if len(a)!=387 or len(b)!=642 or any(b.get(p)!=x for p,x in a.items()):
        raise ValueError('historical preservation or roster')
    req=('\n'.join(oid for _,oid in b.values())+'\n').encode()
    got=subprocess.run(['git','cat-file','--batch'],cwd=BASE,input=req,stdout=subprocess.PIPE,check=True).stdout
    pos=0;inventory=[]
    for p,(mode,oid) in b.items():
        end=got.index(b'\n',pos);head=got[pos:end].decode().split()
        if head[:2]!=[oid,'blob'] or len(head)!=3:raise ValueError('blob header')
        n=int(head[2]);pos=end+1;raw=got[pos:pos+n]
        if len(raw)!=n or got[pos+n:pos+n+1]!=b'\n':raise ValueError('blob content')
        pos+=n+1;inventory.append(dict(path=p,mode=mode,oid=oid,sha256=sha(raw),bytes=n,unchanged_from_dev07=p in a))
    if pos!=len(got):raise ValueError('blob tail')
    return dict(schema='methodology_technical_content_lock_dev33_v1',snapshot=SNAP,tree=git('rev-parse',SNAP+'^{tree}').decode().strip(),
        predecessor=PREV,predecessor_count=len(a),historical_unchanged=len(a),artifact_count=len(b),new_artifacts=len(b)-len(a),
        artifact_bytes=sum(x['bytes'] for x in inventory),artifacts=inventory,
        exact_seen_roots=49,known_lineage_components=48,independence_verified=False,
        historical_runner_recovered=False,human_gold=False,scientific_partition_frozen=False,
        calibration_holdout_accessed=False,model_training=False,scientific_acceptance=False,
        latest_complete_msi_suite=555,additional_pre_review_anchor_checks=2,pending_a014_blind_votes=True)
def scientific_guard(lock):
    if lock!=build():raise ValueError('technical lock mismatch')
    if not all(lock[k] for k in ('independence_verified','historical_runner_recovered','human_gold','scientific_partition_frozen','scientific_acceptance')):
        raise ValueError('technical snapshot is not scientific admission')
    return True
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['artifact_count'],d['artifact_bytes'],d['historical_unchanged'])
