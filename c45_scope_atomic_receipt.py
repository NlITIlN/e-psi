"""Prospective C45 receipt scorer; pair-key binding, literal witness and per-field comparison."""
from collections import Counter,defaultdict
from itertools import combinations
from b_runner_dev01 import strict_json,canonical,sha
from c45_scope_atomic_plan import load,PROVIDERS,ART
FIELDS={'item_id','fact_id','coverage','truth','components','additional_unsupported','quote'}
def valid(r,item):
    if not isinstance(r,dict) or set(r)!=FIELDS:return 'schema'
    if (r['item_id'],r['fact_id'])!=(item['item_id'],item['fact_id']):return 'binding'
    c,t,parts,extra,q=(r[x] for x in ('coverage','truth','components','additional_unsupported','quote'))
    if c not in ('P','M','U') or t not in ('S','C','U','NA') or extra not in ('Y','N','U'):return 'enum'
    if not isinstance(parts,dict) or set(parts)!=set(item['components']) or any(v not in ('Y','W','M','U') for v in parts.values()):return 'component_schema'
    if c=='M' and (t!='NA' or q is not None or any(v!='M' for v in parts.values())):return 'M_contract'
    if c=='P' and (t=='NA' or not isinstance(q,str) or not q or q not in item['answer']):return 'P_contract_or_nonliteral'
    if c=='U' and (t!='U' or (q is not None and (not isinstance(q,str) or not q or q not in item['answer']))):return 'U_contract'
    return None
def flattened(r):
    return {'coverage':r['coverage'],'truth':r['truth'],'additional_unsupported':r['additional_unsupported'],**{'component:'+k:v for k,v in r['components'].items()}}
def evaluate(texts):
    packets,key,maps,m=load()
    if set(texts)-set(packets):raise ValueError('unknown provider')
    groups={};rows=[];by=defaultdict(dict)
    for provider,p in packets.items():
        items=strict_json(p.split('ITEMS:\n',1)[1].encode());lookup={x['item_id']:x for x in items};ref={x['item_id']:x for x in key[provider]}
        seen=defaultdict(list);unparsed=[];counts=Counter(planned=12);fields=defaultdict(Counter)
        for n,line in enumerate(texts.get(provider,'').splitlines(),1):
            if not line.strip():continue
            try:
                r=strict_json(line.encode())
                if not isinstance(r,dict) or not isinstance(r.get('item_id'),str) or r['item_id'] not in lookup:raise ValueError('unknown_item')
                seen[r['item_id']].append(r)
            except (TypeError,ValueError) as e:unparsed.append(dict(line=n,reason=str(e)))
        for i,item in lookup.items():
            raw=seen[i];reason='missing' if not raw else 'duplicate' if len(raw)!=1 else valid(raw[0],item)
            row=dict(provider=provider,item_id=i,fact_id=item['fact_id'],case=maps[provider][i],valid=reason is None,reason=reason,row=raw[0] if len(raw)==1 else None)
            if reason is None:
                r=raw[0];f=flattened(r);g=flattened(ref[i]);matches={s:f[s]==g[s] for s in g}
                counts['valid']+=1;counts['exact_fields']+=all(matches.values())
                counts['literal_quote']+=isinstance(r['quote'],str) and r['quote'] in item['answer']
                counts['unique_quote']+=isinstance(r['quote'],str) and item['answer'].count(r['quote'])==1
                row['matches']=matches;row['quote_unique']=item['answer'].count(r['quote'])==1 if isinstance(r['quote'],str) else None
                by[maps[provider][i]][provider]=f
                for s in matches:fields[s]['matched']+=matches[s];fields[s]['valid']+=1
            else:counts['invalid_or_missing']+=1;counts[reason]+=1
            for s in flattened(ref[i]):fields[s]['planned']+=1
            rows.append(row)
        groups[provider]=dict(counts=counts,fields={f:dict(c) for f,c in fields.items()},unparsed=unparsed,submitted_response=provider in texts)
    pairs={}
    for a,b in combinations(PROVIDERS,2):
        comparable=[(k,v[a],v[b]) for k,v in by.items() if a in v and b in v]
        counts=Counter(planned=12,comparable=len(comparable))
        for _,fa,fb in comparable:
            counts['exact_fields_agree']+=fa==fb
            for f in fa:counts['field_pairs']+=1;counts['field_agree']+=fa[f]==fb[f]
        pairs[a+':'+b]=dict(counts)
    return dict(schema='methodology_c45_annotation_receipt_v1',manifest_sha256=sha(canonical(m)),groups=groups,pairs=pairs,rows=rows,planned_votes=36,qualifying_votes=sum(g['counts'].get('valid',0) for g in groups.values()),human_gold=False,scientific_acceptance=False,independence_claimed=False,imputed=False)