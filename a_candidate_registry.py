"""Lossless row registry for the 65 authored A candidates, not an admitted dataset."""
from pathlib import Path
import json,re,hashlib
from collections import Counter
BASE=Path(__file__).parent

def txt(rel):return (BASE/rel).read_text(encoding='utf-8-sig')
def js(rel):return json.loads((BASE/rel).read_bytes())
def common(v):
    z={r['code'] for r in v.values()};return next(iter(z)) if len(z)==1 else None

def record(batch,root,ident,answer,key,votes,source,receipt,flags=(),corrected=None):
    if len(votes)!=3 or not answer:raise ValueError('incomplete authored candidate')
    return dict(batch=batch,root=root,case_id=ident,answer=answer,answer_sha256=hashlib.sha256(answer.encode()).hexdigest(),author_original_key=key,author_corrected_key=corrected,observed_provider_labels=votes,machine_unanimous_code=common(votes),review_flags=list(flags),disposition='quarantine_label_disagreement' if flags else 'machine_provisional_not_admitted',scope='reserved_train_only_candidate',exclude_future_calibration_holdout=True,human_gold=False,scientific_admission=False,source_packet=source,receipt=receipt)

def a001():
    sp='docs/v36_train_annotation_packet_a001.md';rp='evidence/v36_a001_machine_annotation_2026-12-22.md';s=txt(sp);t=txt(rp)
    answers=dict(re.findall(r'^- ([A-Z0-9]{3}): (.+)$',s,re.M));table=[x.strip().strip('|').split('|') for x in t.splitlines() if x.startswith('| ')];by_answer={v:k for k,v in answers.items()};found={}
    blocks=re.findall(r'```text\s*\n(.*?)```',t,re.S);assert len(blocks)==3
    raw={}
    for provider,block in zip(('qwen','deepseek','studio'),blocks):
        raw[provider]={}
        for l in block.strip().splitlines():
            c=[x.strip() for x in l.split('|')];assert len(c)>=6;raw[provider][c[0]]=dict(blind_id=c[0],code=c[1]+c[3],raw_line=l)
    for line in table:
        q=[x.strip() for x in line]
        if q[0] not in by_answer:continue
        answer=q[0]; ident=by_answer[answer]; key=q[1].replace('/','');votes={p:raw[p][k] for p,k in zip(raw,q[2:5])};assert all(x['code']==key for x in votes.values())
        found[ident]=record('a001','nasa_moon_facts','a001_'+ident,answer,key,votes,sp,rp)
    assert len(found)==4;return [found[k] for k in answers]

def a002():
    sp='docs/v36_train_annotation_packet_a002.md';rp='evidence/v36_a002_machine_annotation_2026-12-22.md';s=txt(sp);t=txt(rp)
    cases={int(i):(key,a) for i,key,a in re.findall(r'^(\d+)\. `([^`]+)` \*\*(.*?)\*\*',s,re.M)}; assert len(cases)==8
    maps={}
    for p,label in [('qwen','Qwen'),('deepseek','DeepSeek'),('studio','Gemini AI Studio')]:
        l=next(x for x in s.splitlines() if x.startswith(label+':'));maps[p]={int(i):id for id,i in re.findall(r'([A-Z0-9]+)=(\d+)',l)}
    raw={}
    for p,block in zip(maps,re.findall(r'```text\s*\n(.*?)```',t,re.S)):
        raw[p]={}
        for l in block.strip().splitlines():
            c=l.split('|',5);raw[p][c[0]]=dict(blind_id=c[0],code=''.join(c[1:5]),raw_line=l)
    assert set(raw)==set(maps)
    out=[]
    for i,(key,a) in cases.items():
        votes={p:raw[p][ids[i]] for p,ids in maps.items()};assert all(v['code']==key for v in votes.values());out.append(record('a002','noaa_ocean_depth',f'a002_{i:02}',a,key,votes,sp,rp))
    return out

def a003():
    sp='docs/v36_train_annotation_packet_a003.md';rp='evidence/v36_a003_machine_annotation_2026-12-22.md';s=txt(sp);t=txt(rp)
    cases={int(i):(family,key,a) for i,family,key,a in re.findall(r'^(\d+)\. \[([WTL])\] `([^`]+)` \*\*(.*?)\*\*',s,re.M)};assert len(cases)==12;roots={'W':'usgs_earth_water','T':'nist_si_base_units','L':'nps_statue_liberty'};out=[]
    for l in t.splitlines():
        if not re.match(r'^\| \d+ \|',l):continue
        x=[v.strip() for v in l.strip('|').split('|')];i=int(x[0]);f,key,answer=cases[i];assert key==x[1]
        votes={p:dict(zip(('blind_id','code'),map(str.strip,v.split('/')))) for p,v in zip(('qwen','deepseek','studio'),x[3:6])};corrected=x[2] if x[2]!=key else None;flags=['author_key_erratum_and_x_u_disagreement'] if corrected else []
        out.append(record('a003',roots[f],f'a003_{i:02}',answer,key,votes,sp,rp,flags,corrected))
    assert len(out)==12;return out

def later(batch):
    sp='fixtures/task_a_source_backed_'+batch+'.json';rp='evidence/v36_'+batch+'_machine_annotation_2026-12-22.json';f=js(sp);r=js(rp);roots={x['letter']:x['root'] for x in f['families']};rows={}
    for p,a in r['providers'].items():
        expected={x['blind_id']:x['case_id'] for x in f['dispatch_manifest'][p]};rows[p]={}
        for v in a['verdicts' if batch=='a004' else 'rows']:
            i=expected[v['blind_id']];assert i not in rows[p] and (batch=='a004' or v['case_id']==i)
            rows[p][i]=dict(code=v['x']+v['o']+v['u'] if batch=='a004' else v['key'],raw_record=v,blind_id=v['blind_id'])
        assert set(rows[p])=={x['id'] for x in f['cases']}
    bad={(p,ident) for p,ident,*_ in r.get('substring_discrepancies',[])};out=[]
    for c in f['cases']:
        i=c['id'];v={p:table[i] for p,table in rows.items()};flags=[]
        if batch=='a004' and i=='a004_09':flags.append('period_slot_disagreement_despite_equal_codes')
        if batch=='a005':
            if any(not a['raw_record']['qualifier_match'] for a in v.values()): flags.append('qualifier_applicability_disagreement')
            if any((p,a['blind_id']) in bad for p,a in v.items()):flags.append('nonexact_reported_slot_quote')
        if common(v)!=c['author_key']:flags.append('code_disagreement')
        out.append(record(batch,roots[c['family']],i,c['answer'],c['author_key'],v,sp,rp,flags))
    return out

def registry():
    rows=a001()+a002()+a003()+later('a004')+later('a005');assert len(rows)==len({r['case_id'] for r in rows})==65 and len({r['root'] for r in rows})==14
    return dict(scope='machine_provisional_train_only_authored_registry',scientific_train_frozen=False,human_gold=False,training_performed=False,notes='A001 key from frozen receipt; A002/3 legacy code schema retained without conflating axes; A003 erratum separate from original. A004 full slot matrix not available; A005 complete per-slot machine rows with explicit disagreement flags. All are candidate content only, not admitted or new independent samples.',counts=dict(Counter(r['disposition'] for r in rows)),rows=rows)
if __name__=='__main__':
    d=registry();p=BASE/'evidence'/'v36_a_candidate_registry_2026-12-23.json'
    with p.open('x',encoding='utf8') as f:json.dump(d,f,ensure_ascii=True,indent=2);f.write('\n')
    print(d['counts']);print([(r['case_id'],r['review_flags']) for r in d['rows'] if r['review_flags']])
