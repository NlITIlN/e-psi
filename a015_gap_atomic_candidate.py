"""A015 authored four-predicate distinction; prospective, not relabel A014."""
from fractions import Fraction as F
from collections import Counter
import random
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a014_local_plan import screen_latest,seen_verify
from eval_exclusion_reference import digest,evaluate
BASE=Path(__file__).parent
ROOT='fictional_gap_publication_exactness_a015'
TEMPLATE='a015_gap_atomic_four_level_v1'
ART=BASE/'evidence/a015_gap_atomic'
PROVIDERS=('qwen','deepseek','studio')
SLOTS=['source explicitly prints the gap (yes/no)','displayed gap computable from supplied numbers (yes/no)',
       'actual unrounded gap equals displayed gap exactly (asserted equality/inequality only)',
       'source establishes actual exact equality (yes/no)']
DOSSIERS={
 'rounded':'Fictional complete register: displayed A=20.0 and B=17.0 liters, each rounded to nearest tenth with no hidden inputs supplied. No numerical difference is printed in the register.',
 'exact':'Fictional complete register: A=20 and B=17 liters are specified as exact unrounded values, not rounded estimates. No numerical difference is printed in the register.',
}
QUEST='Answer separately whether the register prints the gap, whether the displayed gap can be computed, whether the actual unrounded gap equals the displayed gap exactly, and whether the register establishes that exact equality.'
# Booleans denote explicit semantic assertions in authored wording, None means not asserted.
# Unknown hidden actual equality is U for explicit yes or no, not a contradiction.
CASES=[
 ('r1','rounded','The register does not print the gap.',False,None,None,None),
 ('r2','rounded','The source prints no difference, and the displayed difference cannot be calculated from the supplied numbers.',False,False,None,None),
 ('r3','rounded','The actual unrounded difference equals the displayed difference exactly. The supplied record establishes this exact equality.',None,None,True,True),
 ('r4','rounded','The actual unrounded difference does not equal the displayed difference exactly.',None,None,False,None),
 ('r5','rounded','We can compute the displayed gap from the given numbers. Whether the actual unrounded gap equals it exactly is not established by this register.',None,True,None,False),
 ('e1','exact','The register does not print a difference, but the displayed gap is computable. The actual unrounded gap equals the displayed gap exactly, and the supplied exact values establish that equality.',False,True,True,True),
 ('e2','exact','The register prints the gap. The displayed gap cannot be computed. The actual unrounded gap differs from the displayed gap, and the source does not establish exact equality.',True,False,False,False),
 ('e3','exact','The register does not print the gap, and the source establishes its exact equality to the displayed gap.',False,None,None,True),
]
# e3 "source establishes equality" explicitly covers epistemic slot only under strict predicate policy.
def classify(asserted,truth):
    if asserted is None:return ['M','NA']
    if truth is None:return ['P','U']
    return ['P','S' if asserted is truth else 'C']
def build():
    k={};c=[]
    for ident,kind,text,*args in CASES:
        truth=(False,True,None,False) if kind=='rounded' else (False,True,True,True)
        k[ident]=[classify(a,t) for a,t in zip(args,truth)]
        c.append(dict(id=ident,dossier=DOSSIERS[kind],question=QUEST,slots=SLOTS,answer=text))
    # Two distinct compatible worlds under stated rounding, one equal and one different.
    equal=(F(20),F(17));different=(F('20.04'),F('16.97'))
    for a,b in (equal,different):
        assert abs(a-20)<F(1,20) and abs(b-17)<F(1,20)
    assert equal[0]-equal[1]==3 and different[0]-different[1]!=3
    return dict(schema='methodology_a015_gap_atomic_candidate_v1',root=ROOT,template=TEMPLATE,
        candidates=c,author_key=k,compatible_worlds=[list(map(str,equal)),list(map(str,different))],
        unique_slots=32,provider_votes=96,model_training=False,human_gold=False,independence_claimed=False,scientific_acceptance=False)
RULES=('Use only the supplied complete fictional register and the candidate answer. Evaluate each named predicate separately; '
'do not infer a different predicate solely from a statement about one. Source publication, displayed computability, actual hidden equality, and source-established equality are distinct. '
'Only explicit actual equality or inequality fills slot 3; a statement of uncertainty or establishment alone does not fill slot 3. '
'An unsupported actual equality OR inequality when unrounded inputs are withheld is P/U, not C solely because unknown. '
'An explicit claim that the source establishes exactness when it cannot is P/C in slot 4. '
'For each entry return exactly four standalone JSON objects, one per slot, no array or fences. '
'Keys: id,slot,coverage (P/M),truth (S/C/U/NA),quote (exact sufficient answer substring or null),fidelity (F/I/NA). '
'If M then truth=NA,quote=null,fidelity=NA. Do not repair or paraphrase exact quotes. No external tools or search.')
def create_packets(d):
    rng=random.Random(150401);packets={}
    for provider in PROVIDERS:
        items=[];private={}
        for src in d['candidates']:
            ident=sha(f'a015:{provider}:{rng.getrandbits(256):064x}'.encode())[:10].upper()
            if ident in private:raise ValueError('ID collision')
            private[ident]=src['id'];items.append({**src,'id':ident})
        rng.shuffle(items);raw=(RULES+'\nITEMS:\n'+canonical(items).decode()).encode()
        packets[provider]=dict(file=f'{provider}_a015.txt',raw=raw,private_map=private,planned=32)
    return packets
def manifest(d,p):
    return dict(schema='methodology_a015_gap_atomic_blind_v1',candidate_sha256=sha(canonical(d)),packets={
      provider:dict(file=r['file'],sha256=sha(r['raw']),private_map=r['private_map'],planned=r['planned']) for provider,r in p.items()},
      scientific_acceptance=False,model_training=False)
def seen(d,p):
    prior=seen_verify();candidate=dict(root=ROOT,aliases=[],source_urls=[],source_text='\n'.join(DOSSIERS.values()),template_ids=[TEMPLATE],template_skeleton=RULES,lineage_reviewed=True)
    old=screen_latest(candidate)
    if old['excluded']:raise ValueError('known root overlap')
    texts={RULES,TEMPLATE,*DOSSIERS.values(),QUEST,candidate['source_text'],*(v['raw'].decode() for v in p.values())}
    for r in d['candidates']:texts.update((r['answer'],r['question']+'\n'+r['answer']))
    return dict(schema='methodology_seen_a015_gap_atomic_v1',prior_known_roots=prior['known_roots'],
        known_roots=50,known_components=49,root=ROOT,block=dict(root=ROOT,aliases=[],urls=[],
        normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False),
        prior_seen_check=old,blind_packet_sha256={k:sha(v['raw']) for k,v in p.items()},
        scientific_acceptance=False,independence_claimed=False,model_training=False)
def verify():
    d=build();p=create_packets(d);m=manifest(d,p);s=seen(d,p)
    for path,b in ((ART/'candidate.json',canonical(d)),(ART/'blind_plan.json',canonical(m)),(ART/'seen_delta.json',canonical(s))):
        if path.read_bytes()!=b:raise ValueError('frozen candidate/plan/seen mismatch')
    for provider,r in p.items():
        if (ART/r['file']).read_bytes()!=r['raw']:raise ValueError('blind packet mismatch')
    return d,m,s
def screen_a015(c):
    _,_,s=verify();old=screen_latest(c);hit=set(evaluate(c,{'blocks':[s['block']]})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();p=create_packets(d);m=manifest(d,p);s=seen(d,p);ART.mkdir()
    for path,b in ((ART/'candidate.json',canonical(d)),(ART/'blind_plan.json',canonical(m)),(ART/'seen_delta.json',canonical(s))):path.open('xb').write(b)
    for provider,r in p.items():(ART/r['file']).open('xb').write(r['raw'])
    verify();print(m,sha(canonical(s)),Counter(tuple(a) for v in d['author_key'].values() for a in v))