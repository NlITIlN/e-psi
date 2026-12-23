"""A015 pre-read scoring: literal stated slot policy, not human truth."""
from collections import Counter,defaultdict
from a015_gap_atomic_candidate import verify,create_packets,PROVIDERS
from a010_annotation_reference import parse
from b_runner_dev01 import strict_json
def analyze(texts):
    d,m,s=verify();p=create_packets(d)
    if set(texts)-set(PROVIDERS):raise ValueError('provider roster')
    groups=defaultdict(list);rows=[];per={};errors={}
    for provider,r in p.items():
        items=strict_json(r['raw'].split(b'\nITEMS:\n',1)[1]);parsed,err=parse(texts.get(provider,''),{'rows':items})
        counts=Counter(planned=32);errors[provider]=err
        for item in items:
            key=r['private_map'][item['id']]
            for j in range(1,5):
                o=parsed.get((item['id'],j));structure=bool(o and o['structure_valid'] and
                       ((o['coverage']=='P' and o['fidelity'] in ('F','I')) or (o['coverage']=='M' and o['fidelity']=='NA')))
                qualified=bool(structure and o['contract_qualified'])
                target=d['author_key'][key][j-1];match=[o['coverage'],o['truth']]==target if qualified else None
                row=dict(provider=provider,case=key,slot=j,raw_observation=o,structure_valid=structure,qualified=qualified,
                         author_label=target,author_match=match,policy_scope_only=(key=='e3' and j==3))
                counts['observed']+=o is not None;counts['structure_valid']+=structure;counts['qualified']+=qualified
                counts['author_match']+=match is True
                if structure and o['coverage']=='P':counts['quote_required']+=1;counts['quote_exact_unique']+=o['quote_exact_unique'] is True
                groups[(key,j)].append(row);rows.append(row)
        per[provider]=dict(counts)
    paired={}
    for i,a in enumerate(PROVIDERS):
        for b in PROVIDERS[i+1:]:
            compare=agree=0
            for g in groups.values():
                rr={x['provider']:x for x in g}
                if rr[a]['qualified'] and rr[b]['qualified']:
                    compare+=1
                    agree+=all(rr[a]['raw_observation'][k]==rr[b]['raw_observation'][k] for k in ('coverage','truth'))
            paired[a+':'+b]=dict(comparable=compare,coverage_truth_agree=agree)
    unanimous=0;full=0
    for g in groups.values():
        if all(r['qualified'] for r in g):
            full+=1
            unanimous+=len({(r['raw_observation']['coverage'],r['raw_observation']['truth']) for r in g})==1
    return dict(schema='methodology_a015_gap_atomic_pre_read_v1',per_provider=per,errors=errors,rows=rows,
        paired=paired,fully_qualified=full,unanimous_coverage_truth=unanimous,planned=96,
        author_key_provisional=True,exact_quote_is_semantic_validation=False,scientific_acceptance=False,model_training=False,human_gold=False)