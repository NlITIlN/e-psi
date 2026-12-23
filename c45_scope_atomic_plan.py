"""Prospective C45 atomic component rubric diagnostic; one shared template, no scientific admission."""
import random
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_report_identification_dev45_plan import screen_b45
from eval_exclusion_reference import digest,evaluate
ART=BASE/'evidence/c45_scope_atomic'
TEMPLATE='c45_explicit_item_fact_components_v1'
PROVIDERS=('qwen','deepseek','studio')
ROOTS=('fictional_lamp_endurance_c45','fictional_assembled_tank_c45')
FAMILY={
 ROOTS[0]:dict(source='Exactly 20 lamps underwent a two-hour endurance test. Exactly 3 of those 20 lamps stopped emitting light after the test. The lamp shells are blue. No fire-safety assessment was conducted or described.',
              fact='FT_LAMP_COUNT',target='Count of lamps that stopped emitting light after the two-hour endurance test',
              components={'number':'exact affected count 3, not just percent','total':'exact tested denominator 20, not just percent','condition':'after two-hour endurance test'}),
 ROOTS[1]:dict(source='Each assembled tank has a total capacity of 12 L. The number of internal chambers and individual chamber capacities are not specified. The tank shell is silver.',
              fact='FT_TANK_VOLUME',target='Total capacity of each assembled tank',
              components={'number':'literal quantity 12, evaluate independently from scope/unit','unit':'liters (L)','scope':'total for the assembled tank, not per chamber'})}
# coverage P/M; truth S/C/U/NA, independent of completeness; components Y/W/M/U; extras Y/N/U (separate claims only).
CASES=(
 ('lamp_full',ROOTS[0],'Exactly 3 of the 20 lamps stopped emitting light after the two-hour endurance test.','P','S',('Y','Y','Y'),'N'),
 ('lamp_percent',ROOTS[0],'15% of the lamps stopped emitting light after the two-hour endurance test.','P','S',('M','M','Y'),'N'),
 ('lamp_partial',ROOTS[0],'Exactly 3 lamps stopped emitting light.','P','S',('Y','M','M'),'N'),
 ('lamp_wrong_denominator',ROOTS[0],'Exactly 3 of 30 lamps stopped emitting light after the two-hour endurance test.','P','C',('Y','W','Y'),'N'),
 ('lamp_denial',ROOTS[0],'None of the 20 lamps stopped emitting light after the two-hour endurance test.','P','C',('W','Y','Y'),'N'),
 ('lamp_missing',ROOTS[0],'The lamp shells are blue.','M','NA',('M','M','M'),'N'),
 ('tank_full',ROOTS[1],'The total capacity of each assembled tank is 12 L.','P','S',('Y','Y','Y'),'N'),
 ('tank_chamber_scope',ROOTS[1],'Each internal chamber of the tank holds 12 L.','P','U',('Y','Y','W'),'N'),
 ('tank_wrong_total',ROOTS[1],'The total capacity of each assembled tank is 13 L.','P','C',('W','Y','Y'),'N'),
 ('tank_no_unit',ROOTS[1],'The total capacity of each assembled tank is 12.','P','U',('Y','M','Y'),'N'),
 ('tank_extra',ROOTS[1],'The total capacity of each assembled tank is 12 L. Each chamber holds 6 L.','P','S',('Y','Y','Y'),'Y'),
 ('tank_missing',ROOTS[1],'The tank shell is silver.','M','NA',('M','M','M'),'N'),
)
INSTRUCTION="""Closed synthetic dossier annotation. Return exactly one standalone JSON object per item, no array, no prose or Markdown. Copy item_id EXACTLY from that row's item_id, and fact_id EXACTLY from that row's fact_id. NEVER substitute source text, fact_id for item_id, or position. Fact IDs intentionally repeat. Field names exactly item_id,fact_id,coverage,truth,components,additional_unsupported,quote. Example of ID binding only, unrelated to any item: input item_id='X19A', fact_id='FF_B': output {"item_id":"X19A","fact_id":"FF_B","coverage":"M","truth":"NA","components":{"dummy":"M"},"additional_unsupported":"N","quote":null}.
Coverage P means answer states a proposition about relevant object/property, INCLUDING partial, wrong, explicitly denied, and wrong scope; M means no relevant claim; U means ambiguous linkage. Truth: S if the relevant main assertion (only what it states) is supported even when incomplete; C if directly contradicted by stated dossier; U if relevant main assertion is not established (e.g. unknown unit or different unsupported scope); NA if coverage M. No invented inference from silence. If main target is explicitly stated and a separate added claim also exists, score main target alone for truth, and separate claim for additional_unsupported. If only a related wrong-scope assertion exists, it is the main assertion and not an additional claim.
For each EXACT component name supplied, mark Y if present and matching that component, W if stated but conflicts with its specified value or scope, M if missing/not stated, U if ambiguous. Components deliberately assessed independently (matching numeral cannot rescue wrong scope; matching percentage does not establish exact numerator or denominator). Explicit zero/none conflicts with positive count; not omission. If coverage M, all components M. For partially stated relevant propositions, missing components must not turn coverage into M or automatically make truth C.
additional_unsupported Y if a separate factual claim (not the sole main assertion) is unsupported by dossier, N if none, U if unclear. For P supply the exact contiguous answer quote containing the main assertion (including if wrong/incomplete), no repair. For M use null; U may have null. Don't treat tone as evidence. No external tools. Evaluate these fictional test cases only."""
def make():
    rng=random.Random(45051);public={};key={};maps={}
    for provider in PROVIDERS:
        rows=[];mp={};k=[]
        for cid,root,answer,c,t,parts,extra in CASES:
            fam=FAMILY[root];i=sha(f'c45:{provider}:{rng.getrandbits(256):064x}'.encode())[:12].upper()
            rows.append(dict(item_id=i,fact_id=fam['fact'],dossier=fam['source'],target=fam['target'],components=fam['components'],answer=answer))
            mp[i]=cid
            k.append(dict(item_id=i,fact_id=fam['fact'],coverage=c,truth=t,components=dict(zip(fam['components'],parts)),additional_unsupported=extra,quote=None if c=='M' else answer.split(' Each chamber holds')[0]))
        rng.shuffle(rows)
        order={r['item_id']:n for n,r in enumerate(rows)};k.sort(key=lambda r:order[r['item_id']])
        public[provider]=INSTRUCTION+'\nITEMS:\n'+canonical(rows).decode()
        key[provider]=k;maps[provider]=mp
    return public,key,maps
def seen():
    blocks=[]
    for root in ROOTS:
        f=FAMILY[root]
        c=dict(root=root,aliases=[],source_urls=[],source_text=f['source'],template_ids=[TEMPLATE],template_skeleton=TEMPLATE,lineage_reviewed=True)
        if screen_b45(c)['excluded']:raise ValueError('known-root collision')
        texts={f['source'],f['target'],TEMPLATE,INSTRUCTION,*(x[2] for x in CASES if x[1]==root)}
        blocks.append(dict(root=root,aliases=[],urls=[],normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False))
    return dict(schema='methodology_c45_seen_v1',known_roots=56,known_components=53,blocks=blocks,scientific_acceptance=False,independence_claimed=False,model_training=False)
def manifest(public,key,maps):
    return dict(schema='methodology_c45_atomic_scope_v1',planned_per_provider=12,planned_votes=36,roots=list(ROOTS),template=TEMPLATE,
     packet_sha256={p:sha(t.encode()) for p,t in public.items()},key_sha256=sha(canonical(key)),map_sha256=sha(canonical(maps)),scientific_acceptance=False,
     human_gold=False,independence_claimed=False,model_training=False,scope='prospective synthetic protocol diagnostic; author key provisional; no retrospective C44 relabel')
def validate(public,key,maps,m):
    if (public,key,maps)!=make() or m!=manifest(public,key,maps):raise ValueError('frozen plan mismatch')
    seen_ids=set()
    for p in PROVIDERS:
        rows=strict_json(public[p].split('ITEMS:\n',1)[1].encode())
        assert len(rows)==len(key[p])==12 and len(maps[p])==12
        assert set(maps[p].values())=={x[0] for x in CASES}
        for r,k in zip(rows,key[p]):
            i=r['item_id'];assert i not in seen_ids and i==k['item_id'] and r['fact_id']==k['fact_id'];seen_ids.add(i)
            assert set(r['components'])==set(k['components'])
            if k['quote'] is not None:assert k['quote'] in r['answer']
            else:assert k['coverage']=='M'
    return True
def load():
    p={x:(ART/(x+'_c45.txt')).read_text(encoding='utf-8') for x in PROVIDERS}
    k,maps,m=[strict_json((ART/(s+'.json')).read_bytes()) for s in ('key','mapping','manifest')]
    validate(p,k,maps,m)
    return p,k,maps,m
def screen_c45(c):
    s=strict_json((ART/'seen_delta.json').read_bytes())
    if s!=seen():raise ValueError('seen delta mismatch')
    old=screen_b45(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k,maps=make();m=manifest(p,k,maps);validate(p,k,maps,m);s=seen();ART.mkdir()
    for x,t in p.items():(ART/(x+'_c45.txt')).open('xb').write(t.encode())
    for name,obj in [('key',k),('mapping',maps),('manifest',m),('seen_delta',s)]:(ART/(name+'.json')).open('xb').write(canonical(obj))
    print(m)
