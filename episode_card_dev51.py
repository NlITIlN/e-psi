"""Prospective R12 technical episode card; deterministic packet-to-component lineage."""
from fractions import Fraction as F
from episode_card_dev27 import validate_quote,digest
from packet_partial_dev34 import PacketState,summary
from b_runner_dev01 import canonical,sha
METRICS=('received_coverage','qualified_planned','qualified_given_received','packet_gated_planned')
def require(x,msg):
    if not x:raise ValueError(msg)
def build(plan, sources, observations):
    require(set(plan)=={'episode_id','scope','packets','basis','alternative','next_check'},'plan schema')
    require(plan['scope']=='method-development/evaluation' and all(isinstance(plan[k],str) and plan[k].strip() for k in ('episode_id','basis','alternative','next_check')),'scope/description')
    roster=plan['packets'];require(isinstance(roster,list) and roster,'empty roster')
    expected={}
    for x in roster:
        require(set(x)=={'packet_id','planned','source_id'} and type(x['packet_id']) is str and x['packet_id'] and type(x['source_id']) is str and x['source_id'] and type(x['planned']) is int and x['planned']>0,'planned packet')
        require(x['packet_id'] not in expected,'duplicate planned packet');expected[x['packet_id']]=x
    require(len({x['source_id'] for x in roster})==len(roster),'duplicate planned receipt source')
    seen={}
    for o in observations:
        require(set(o)=={'packet_id','observed','structural','qualified','errors','state','quote'},'observation schema')
        i=o['packet_id'];require(i in expected and i not in seen,'unexpected/duplicate receipt')
        p=expected[i];require(o['state'] in ('partial','final'),'explicit observed state only')
        q=o['quote'];validate_quote(q,sources);require(q['source_id']==p['source_id'],'receipt bound to wrong packet')
        # The exact quoted canonical packet record must agree with the structured fields.
        # This authenticates field lineage, not semantic agreement or a source's truth.
        rec={k:o[k] for k in ('packet_id','observed','structural','qualified','errors','state')}
        require(q['quote']==canonical(rec).decode('utf-8'),'packet quote not exact record')
        item=PacketState(p['planned'],o['observed'],o['structural'],o['qualified'],o['errors'],o['state'])
        seen[i]=(item,q)
    packets=[];lineage=[]
    for i,p in expected.items():
        if i in seen:
            obj,q=seen[i];sha256=q['sha256']
        else:
            obj=PacketState(p['planned'],0,0,0,0,'unobserved');q=None;sha256=None
        packets.append(obj)
        lineage.append(dict(packet_id=i,source_id=p['source_id'],source_sha256=sha256,quote=q,state=obj.state,planned=obj.planned,
            received=obj.observed,structural=obj.structural,qualified=obj.qualified,errors=obj.errors))
    s=summary(packets);n=s['planned_slots'];received=s['recognized_slots'];qual=s['qualified_slot_diagnostic'];gated=s['packet_gated_slots']
    # Distinguish technical coverage of the planned roster from unknown semantic scores.
    v={'received_coverage':(received,n),'qualified_planned':(qual,n),'qualified_given_received':(qual,received),'packet_gated_planned':(gated,n)}
    components={}
    for k in METRICS:
        numerator,denominator=v[k];require(denominator>=0 and 0<=numerator<=denominator,'arithmetic census')
        components[k]=dict(state='observed' if denominator else 'undefined',value=str(F(numerator,denominator)) if denominator else None,
            numerator=numerator,denominator=denominator,interval=None,reason='technical_count_only' if denominator else 'zero_received',
            packet_ids=list(expected),received_packet_ids=list(seen),unobserved_packet_ids=[i for i in expected if i not in seen])
    card=dict(schema_version='3.5-prospective-technical-lineage',scope=plan['scope'],episode_id=plan['episode_id'],route='research_only',
        basis=plan['basis'],alternative=plan['alternative'],next_check=plan['next_check'],quotes=[x['quote'] for x in lineage if x['quote'] is not None],
        raw_lineage=lineage,components=components,source_hashes={k:digest(v) for k,v in sorted(sources.items())},
        replay=dict(plan_sha256=sha(canonical(plan)),observations_sha256=sha(canonical(observations)),method='deterministic_exact_packet_census'),
        scientific_score=None,semantic_reference=False,logistic_candidate_fitted=False,scientific_acceptance=False,model_training=False)
    return card
def validate(card,plan,sources,observations):
    require(card==build(plan,sources,observations),'card differs from deterministic lineage reconstruction')
    return True
