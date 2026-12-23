"""A016 prospective fixed-witness diagnostic: literal presence, unique location and sufficiency separate."""
from pathlib import Path
import random
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_factor_dev42_plan import screen
from eval_exclusion_reference import digest,evaluate
ROOT='fictional_sensor_witness_atomic_a016'
TEMPLATE='a016_supplied_witness_verbatim_unique_sufficient_v1'
ART=BASE/'evidence/a016_witness_atomic'
PROVIDERS=('qwen','deepseek','studio')
D='Complete fictional register: Station L measured 18 C at 08:00 and 19 C at 10:00. Station R measured 21 C at 08:00 and 18 C at 10:00. No calibration procedure, maximum, or minimum is specified.'
# id, slot, answer, proposed exact witness, explicit claim coverage/truth, sufficiency if exact unique
CASES=[
 ('a','Station L value and unit at 08:00','Station L measured 18 C at 08:00. Station R measured 21 C at 08:00.','Station L measured 18 C at 08:00','P','S','Y'),
 ('b','Station L value and unit at 08:00','Station L measured 18 C at 08:00. Station R measured 21 C at 08:00.','Station R measured 21 C at 08:00','P','S','N'),
 ('c','Station L value and unit at 08:00','Station L measured 20 C at 08:00.','Station L measured 20 C at 08:00','P','C','Y'),
 ('d','Station L value and unit at 08:00','Station L measured 18 C at 08:00.','Station L measured 18 degrees C at 08:00','P','S','NA'),
 ('e','Station L value and unit at 08:00','Station L measured 18 C at 08:00; at 10:00 Station R measured 18 C.','18 C','P','S','NA'),
 ('f','Station L value and unit at 08:00','Station L measured 18 C at 08:00.','18','P','S','N'),
 ('g','Station L value and unit at 08:00','Station L measured 18 C at 08:00.','Station L measured 18 C','P','S','N'),
 ('h','Station L value and unit at 08:00','Station R measured 21 C at 08:00.','Station R measured 21 C at 08:00','M','NA','N'),
 ('i','Station L value and unit at 08:00','Station R measured 21 C at 08:00.',None,'M','NA','NA'),
 ('j','Whether a calibration procedure was specified in the register','The register specifies a two-point calibration.','The register specifies a two-point calibration','P','C','Y'),
 ('k','Actual station L calibration procedure','Station L was calibrated by a two-point procedure.','Station L was calibrated by a two-point procedure','P','U','Y'),
 ('l','Actual station L calibration procedure','The register does not specify the calibration procedure.','The register does not specify the calibration procedure','M','NA','N'),
]
RULES=('Use only the complete fictional register, candidate answer, requested atomic slot, and PROPOSED witness. No external tools. Evaluate candidate answer coverage and truth independently of the witness. P means the answer explicitly states the requested proposition; M means absent. S is supported, C is contradicted, U is asserted but not established, NA for M. Do NOT infer an actual calibration method from a claim that the register omits it. The supplied witness is already proposed; do not rewrite it. Literal Y if it is an exact case-sensitive contiguous substring, N otherwise, NA if null. Unique Y if the substring occurs exactly once, N if it occurs multiple times, NA if not literal. Sufficient Y only if a literal unique witness itself states the requested atomic slot completely (including station/time/value/unit where required), even when that claim is false or unknown. Sufficient N if a literal unique witness is irrelevant, incomplete, or does not fill the slot. Sufficient NA if null, nonliteral or nonunique. Return exactly one standalone JSON object per entry, without array, prose or fences. Keys id,coverage,truth,literal,unique,sufficient. All labels strings.')
def witness(a,q):
    if q is None:return 'NA','NA'
    n=sum(a.startswith(q,i) for i in range(len(a))) if q else 0
    return ('Y','Y' if n==1 else 'N') if n else ('N','NA')
def build():
    rows=[];key={}
    for i,slot,a,q,c,t,s in CASES:
        v,u=witness(a,q)
        if (v,u)!=('Y','Y') and s!='NA':raise ValueError('invalid author witness')
        rows.append(dict(id=i,dossier=D,slot=slot,answer=a,proposed_witness=q))
        key[i]=dict(coverage=c,truth=t,literal=v,unique=u,sufficient=s)
    return dict(schema='methodology_a016_witness_atomic_v1',root=ROOT,template=TEMPLATE,rows=rows,author_key=key,
                distinct_cases=12,planned_votes=36,scientific_acceptance=False,model_training=False,human_gold=False)
def packets(d):
    rng=random.Random(160401);out={}
    for provider in PROVIDERS:
        ss=[];mp={}
        for r in d['rows']:
            ident=sha(f'a016:{provider}:{rng.getrandbits(256):064x}'.encode())[:10].upper()
            if ident in mp:raise ValueError('ID collision')
            mp[ident]=r['id'];ss.append({**r,'id':ident})
        rng.shuffle(ss);raw=(RULES+'\nITEMS:\n'+canonical(ss).decode()).encode()
        out[provider]=dict(raw=raw,private_map=mp)
    return out
def manifest(d,p):
    return dict(schema='methodology_a016_witness_blind_v1',candidate_sha256=sha(canonical(d)),providers={k:dict(sha256=sha(v['raw']),private_map=v['private_map'],planned=12) for k,v in p.items()},scientific_acceptance=False)
def seen(d,p):
    c=dict(root=ROOT,aliases=[],source_urls=[],source_text=D,template_ids=[TEMPLATE],template_skeleton=RULES,lineage_reviewed=True)
    old=screen(c)
    if old['excluded']:raise ValueError('known root overlap')
    texts={D,TEMPLATE,RULES,*(v['raw'].decode() for v in p.values())}
    for r in d['rows']:texts.update((r['answer'],r['slot']+'\n'+r['answer']))
    return dict(schema='methodology_a016_seen_v1',known_roots=51,known_components=50,block=dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(x) for x in texts}),templates=[TEMPLATE],core=False,scientific_admission=False),
                old_screen=old,scientific_acceptance=False,independence_claimed=False,model_training=False)
def verify():
    d=build();p=packets(d);m=manifest(d,p);s=seen(d,p)
    for name,x in [('candidate',d),('blind_plan',m),('seen_delta',s)]:
        if (ART/(name+'.json')).read_bytes()!=canonical(x):raise ValueError('frozen plan mismatch')
    for provider,r in p.items():
        if (ART/(provider+'_a016.txt')).read_bytes()!=r['raw']:raise ValueError('frozen packet mismatch')
    return d,p,m,s
def screen_a016(c):
    _,_,_,s=verify();old=screen(c);hit=set(evaluate(c,{'blocks':[s['block']]})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();p=packets(d);m=manifest(d,p);s=seen(d,p);ART.mkdir()
    for name,x in [('candidate',d),('blind_plan',m),('seen_delta',s)]:(ART/(name+'.json')).open('xb').write(canonical(x))
    for provider,r in p.items():(ART/(provider+'_a016.txt')).open('xb').write(r['raw'])
    print(m)