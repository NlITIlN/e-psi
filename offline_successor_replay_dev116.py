"""Dev116 named, deterministic offline successor candidate replay.
Not the historical suite, no dispatch or claim of scientific-ready status.
"""
from pathlib import Path
import copy,hashlib,importlib,json
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
PARENT='c2f55a284b92447bbece6313a7656fed33130af5'
PINS={
  "ac_runner_field_dev01.py": "347eae01f4b435be4ef7511d446f5b9000dfb591095fd499c7801fad3f1fc20d",
  "b_runner_dev01.py": "61f5b24e433af8f33b99bc5867329f4b886bc15dfa06a36a7b4a18173c9b7282",
  "runner_dev02_supplement.py": "c0386ffdc037f889be16c7e2640b538c98ec5a54ff40e66d1e45a68cea9d5838",
  "source_denominator_dev96.py": "28829e546838d7c4dbcd112206b680b68b7e8f90e123138f1f7e311ac29c0b64",
  "source_eligibility_manifest_dev104.py": "2482781faf5caa2889cd62e71b66099ade2051963572a0608106f94409d614ab",
  "source_intake_dev105.py": "7f7042d03ec272deb8c91f55faaf7c8052fe3e258d27eec048f3584043ded322",
  "readiness_snapshot_dev115.py": "389ff5558d4f70203832f91a4ac53a94611700c464d326d263ebc07f093dc366",
  "evidence/v36_ac_runner_field_plan_dev01.jsonl": "66ef1c10daace10bfaa74c8f4ab0723fc4e60ffe97d01e20128e7080d164d6c9",
  "evidence/v36_b_runner_dev01_plan.jsonl": "fc95925739177ac31884d779e4bdd48a2a0654566ab6fdf5c5a52d2d5122150b",
  "evidence/v36_b_runner_dev01_oracle.jsonl": "a5cb2bc594e61e527b39450be5609ee543241375ee5231891fa6e126709cad09",
  "evidence/v36_b_runner_dev01_requests.jsonl": "85df409c1f5291d6bd1e72ce1bfbb3b5f49ec4650ae8a4508bf26b9a211052cb"
}
STAGES=[
  [
    "ac",
    "ac_runner_field_dev01",
    "build",
    "v36_ac_runner_field_ledger_dev01_2026-12-23.json",
    "72cc91cde7547757949a906f18485cff428f295deb2a9df6262e8bf5748804be",
    [
      "physical_plan_sha256"
    ]
  ],
  [
    "b",
    "b_runner_dev01",
    "build",
    "v36_b_runner_replay_dev01_2026-12-23.json",
    "db5764f21b09abe0a82c513d29f4e59e48cf1945c12e7c97f4e0000f13807d49",
    [
      "physical_artifacts"
    ]
  ],
  [
    "supplement",
    "runner_dev02_supplement",
    "build",
    "v36_runner_dev02_supplement_2026-12-23.json",
    "44f3389b8a93a29249613c7bb553b6c6f4bd76fbb385bde669132e1d79f5cd1d",
    []
  ],
  [
    "source_denominator",
    "source_denominator_dev96",
    "build",
    "v36_dev96_source_denominator.json",
    "0100e33e4b02e6a8c2c462611e15a8ca1e69cd353db3765608042454dd742343",
    []
  ],
  [
    "eligibility",
    "source_eligibility_manifest_dev104",
    "build",
    "v36_dev104_source_eligibility_manifest.json",
    "ca5846ae58dd88ed4b3683fb7a3c4fe2a3a951ae91ad65d060617b0af5af8cff",
    []
  ],
  [
    "intake",
    "source_intake_dev105",
    "report",
    "v36_dev105_source_screen_reference.json",
    "025055b455e66dcdeac6ce09319886eac5cea95d69c40df476f896a6b19bbdcb",
    []
  ],
  [
    "readiness",
    "readiness_snapshot_dev115",
    "report",
    "v36_dev115_actual_readiness.json",
    "96cf9e16e1ad4af1102a978183b15924c739955b535d5c813ca2b3877dcca664",
    []
  ]
]
def digest(data):return hashlib.sha256(data).hexdigest()
def json_normal(v):return json.loads(json.dumps(v,allow_nan=False))
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read_pin(path,sha):
    raw=(ROOT/path).read_bytes()
    require(digest(raw)==sha,'pinned input changed: '+path)
    return raw
def validate_stage(new,old,extras):
    new=json_normal(new)
    require(set(old)==set(new)|set(extras),'stage key mismatch')
    require(not set(new)&set(extras),'unexpected generated physical extras')
    require(new=={k:old[k] for k in new},'stage replay differs')
    return new
def physical_checks(a,b):
    import ac_runner_field_dev01 as ac
    import b_runner_dev01 as br
    raw=read_pin('evidence/v36_ac_runner_field_plan_dev01.jsonl',PINS['evidence/v36_ac_runner_field_plan_dev01.jsonl'])
    require(digest(raw)==a['physical_plan_sha256'],'AC physical plan')
    require([json.loads(l) for l in raw.splitlines()]==ac.plan()[0],'AC plan rows')
    for name,expected in [('plan',b['plan']),('oracle',b['oracle']),('requests',br.projection(b['plan']))]:
        path='evidence/v36_b_runner_dev01_'+name+'.jsonl'
        raw=read_pin(path,PINS[path]);p=b['physical_artifacts'][name]
        require(p['path']==Path(path).name and p['sha256']==digest(raw) and p['rows']==len(expected),'B physical '+name)
        require([json.loads(l) for l in raw.splitlines()]==expected,'B physical contents '+name)
    require(all(set(x)=={'case_id','payload'} for x in br.projection(b['plan'])),'B public projection')
    return {'physical_files_verified':4,'public_projection_no_oracle':True}
def controls():
    import ac_runner_field_dev01 as ac
    import b_runner_dev01 as b
    p,a=ac.plan();o=ac.evidence()
    key=next(k for k in o if k[0]=='a005')
    missing=o.copy();missing.pop(key)
    m=ac.audit(p,a,missing)['counts']['a005']
    require(m['eligible']==384 and m['null:not_observed']==1,'AC missing')
    extra=o.copy();extra[('unplanned','x','y','z')]=o[key]
    try:ac.audit(p,a,extra)
    except ValueError:pass
    else:raise ValueError('AC unplanned accepted')
    wrong=copy.deepcopy(o);wrong[key]['value']='invalid'
    require(ac.audit(p,a,wrong)['counts']['a005']['null:invalid_enum']==1,'AC enum')
    rows=b.plan(20261223,'b-replay-dev01');keys=b.oracle_rows(rows);man=b.manifest(rows,keys);obs,_,_=b.replay(rows)
    def score(x):return b.grade(rows,keys,man,x)
    def rejected(x):
        try:score(x)
        except ValueError:return True
        return False
    require(rejected(obs+[obs[0]]) and rejected(obs+[dict(obs[0],case_id='unplanned')]),'B duplicate or unplanned')
    missing=score(obs[:-1]);require(missing['counts']['eligible']==126 and missing['null_by_reason']['not_observed']==1,'B missing')
    wrong=copy.deepcopy(obs);wrong[0].update(status='ok',text='Probability: .50',reason=None)
    require(score(wrong)['null_by_reason']['invalid_format']>=1,'B parser')
    require(score(obs)['null_by_reason']=={'off_grid':11},'B off-grid preserved')
    expected={k['case_id']:F(k['grid']) for k in keys}
    ideal=[dict(case_id=r['case_id'],status='ok',text=f"Probability: {float(expected[r['case_id']]):.2f}",reason=None) for r in rows]
    s=score(ideal);require(s['counts']['correct']==126 and all(x['control_all_compatible'] and x['gT_residual']['within_rounding_band'] for x in s['blocks']),'B positive control')
    require(not s['scientific_acceptance'],'ideal fixture not scientific')
    return dict(ac_missing_preserved=True,ac_unplanned_rejected=True,ac_invalid_enum_preserved=True,b_duplicate_and_unplanned_rejected=True,b_missing_preserved=True,b_invalid_format_preserved=True,b_offgrid_preserved=True,b_ideal_fixture_correct=126,ideal_fixture_scientific_acceptance=False)
def run():
    # Validate direct stage code + physical plan bytes and every archived receipt before invoking any component.
    for p,s in PINS.items():read_pin(p,s)
    old={name:json.loads(read_pin('evidence/'+file,sha)) for name,mod,fn,file,sha,extra in STAGES}
    phys=physical_checks(old['ac'],old['b'])
    reports={};stage_receipts=[]
    for name,mod,fn,file,sha,extra in STAGES:
        f=getattr(importlib.import_module(mod),fn)
        new=validate_stage(f(),old[name],extra)
        reports[name]=new
        stage_receipts.append(dict(stage=name,handler=mod+':'+fn,expected_receipt='evidence/'+file,expected_sha256=sha,generated_canonical_sha256=digest(canonical(new)),replay_equal=True,checked_physical_fields_separately=extra))
    g=reports['readiness']['readiness']
    require(not g['technical_candidate_complete'] and not g['methodological_readiness_candidate'] and g['trace_route'] is None,'readiness must use actual evidence')
    require(reports['eligibility']['scientific_admitted_n']==0 and reports['intake']['admitted_n']==0,'no admission')
    return dict(schema='v36_dev116_offline_successor_replay_v1',candidate_name='E+Psi* v3.6-RC1-S0 offline replay candidate (not adopted)',scope='method-development/evaluation partition only; replay of prior technical evidence, not fresh experiment or complete original/production runner',parent=PARENT,pins=PINS,stages=stage_receipts,physical_checks=phys,controls=controls(),observed=dict(ac_fields=reports['ac']['result']['counts'],b_calls=reports['b']['score']['counts'],c_events=reports['supplement']['C']['counts'],source_denominator=reports['source_denominator']['counts'],scientific_admitted_n=0),readiness=g,technical_replay_complete=True,historical_runner_complete=False,successor_adopted=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
