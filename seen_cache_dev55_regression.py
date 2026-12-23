"""Prospective regression suite comparing cached composite outcomes with prior known expectations."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from seen_cache_dev55 import audit,unknown,BASE
from a011_source_snapshot import RAW_SHA,ROOT
from seen_content_delta_dev07 import A_PLAN,A_PIN,read
import c_blind_packet_seen_dev52 as p52
def build():
    tests=[];expect={}
    row=next(x for x in read(A_PLAN,A_PIN) if x['root']=='bls_atus_2025_cps_linked')
    c=unknown();c['source_text']=row['payload']['messages'][0]['content']
    tests.append(('bls_linked',c));expect['bls_linked']=(['bls_atus_2025_cps_linked'],['bls_april_2020_employment_snapshot'])
    c=unknown();c['source_snapshot_sha256']=RAW_SHA
    tests.append(('usgs_raw_only',c));expect['usgs_raw_only']=([ROOT],[])
    c=unknown();c['template_ids']=['b_new_structure_dev07'];tests.append(('shared_template',c));expect['shared_template']=(['triangle_density_v1','urn_without_replacement_v1'],[])
    d=strict_json(p52.PATH.read_bytes())
    for x in d['packets']:
        c=unknown();c['source_text']=p52.at(x['path']).decode();name=x['path']
        tests.append((name,c));expect[name]=(x['roots'],[])
    tests.append(('unknown',unknown()));expect['unknown']=([],[])
    out=audit(tests)
    for x in out['outputs']:
        a,b=expect[x['case']];z=x['result']
        if not set(a)<=set(z['direct_collisions']) or not set(b)<=set(z['linked_collisions']) or z['admitted'] or z['independence_verified'] or z['excluded']!=bool(a or b):
            raise ValueError(f'lineage regression: {x["case"]}: {z}')
    out['expected_minimum']={k:dict(direct=v[0],linked=v[1]) for k,v in expect.items()}
    out['cases']=len(tests);return out
if __name__=='__main__':
    d=build();p=BASE/'evidence/v36_seen_cache_dev55_regression.json';p.open('xb').write(canonical(d));print(sha(p.read_bytes()),d['cases'],d['total_seconds'])
