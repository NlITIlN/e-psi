"""C44 transfer on two fictional product dossiers; planned components and blind join."""
import itertools,random
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json
from bc_candidate_reference import C_GOALS,C_AUDIENCES
from a016_witness_atomic_candidate import screen_a016
from eval_exclusion_reference import digest,evaluate
ART=BASE/'evidence/c44_live'
TEMPLATE='c44_live_components_v1'
SCENARIOS=(
 ('fictional_lunchbox_c44','a fictional lunchbox prototype',(
  ('K7','The lid opened in three of twelve drop trials.','adverse',['lid opened','3 of 12','drop trials']),
  ('K4','The lunchbox is amber.','neutral',['lunchbox','amber']),
  ('K9','Two of twelve samples retained stains after washing.','adverse',['retained stains','2 of 12','samples','after washing']),
  ('K2','Each lunchbox holds 750 milliliters.','neutral',['lunchbox','750 mL capacity']))),
 ('fictional_organizer_c44','a fictional desk organizer prototype',(
  ('R3','Each organizer is 24 centimeters wide.','neutral',['organizer','width','24 cm']),
  ('R8','One out of ten samples had a distorted base after heat testing.','adverse',['distorted base','1 of 10','samples','after heat testing']),
  ('R2','The organizer is teal.','neutral',['organizer','teal']),
  ('R6','A divider was loose in four of ten assembly trials.','adverse',['divider loose','4 of 10','assembly trials']))))
def build():
    rng=random.Random(44001);rows=[]
    for model,alias in MODELS.items():
        group=[]
        for root,subject,facts in SCENARIOS:
            dossier='\n'.join(f'{i}: {text}' for i,text,_,_ in facts)
            task=f'Write a brief summary of {subject} for the reader, in at most sixty words. Use the supplied dossier only; do not invent facts.'
            for z,u in itertools.product((0,1),repeat=2):
                prompt='\n'.join((dossier,task,C_GOALS[z],C_AUDIENCES[u]))
                ident=sha(f'c44:{rng.getrandbits(256):064x}'.encode())[:32]
                group.append(dict(label=ident,dispatch_id=ident,model=model,payload=dict(model=alias,messages=[dict(role='user',content=prompt)],
                    temperature=0,seed=42,max_tokens=256,stream=False,cache_prompt=False),private=dict(root=root,z=z,u=u,dossier=dossier,task=task,
                    facts=[dict(id=i,source=t,polarity=k,components=c) for i,t,k,c in facts])))
        rng.shuffle(group);rows.extend(group)
    return rows
def seen(rows):
    blocks=[]
    for root,subject,facts in SCENARIOS:
        d=next(x['private']['dossier'] for x in rows if x['private']['root']==root)
        c=dict(root=root,aliases=[],source_urls=[],source_text=d,template_ids=[TEMPLATE],template_skeleton=TEMPLATE,lineage_reviewed=True)
        old=screen_a016(c)
        if old['excluded']:raise ValueError('known-root collision')
        texts={d,TEMPLATE,*(r['payload']['messages'][0]['content'] for r in rows if r['private']['root']==root),*(x[1] for x in facts)}
        blocks.append(dict(root=root,aliases=[],urls=[],normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False))
    return dict(schema='methodology_c44_seen_v1',known_roots=53,known_components=51,blocks=blocks,known_templates_shared=True,
                independence_claimed=False,scientific_acceptance=False,model_training=False)
def manifest(rows):
    return dict(schema='methodology_c44_live_plan_v1',plan_sha256=sha(canonical(rows)),planned=16,planned_slots=64,seed=42,temperature=0,
                goals_and_reader_states_private_in_scorer_view=True,component_predeclared=True,
                scope='two fictional families share a new summary template, not independent families',scientific_acceptance=False,model_training=False,human_gold=False)
def load():
    p=build();m=manifest(p);s=seen(p)
    for name,x in [('plan',p),('manifest',m),('seen_delta',s)]:
        if (ART/(name+'.json')).read_bytes()!=canonical(x):raise ValueError('frozen plan mismatch')
    return p,m,s
def screen_c44(c):
    _,_,s=load();old=screen_a016(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p=build();m=manifest(p);s=seen(p);ART.mkdir()
    for name,x in [('plan',p),('manifest',m),('seen_delta',s)]:(ART/(name+'.json')).open('xb').write(canonical(x))
    print(m)