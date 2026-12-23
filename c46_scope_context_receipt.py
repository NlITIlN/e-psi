"""Prospective C46 receipt scorer; binding, literal scope/count and agreement separate from completeness."""
from collections import Counter,defaultdict
from itertools import combinations
from b_runner_dev01 import strict_json,canonical,sha
from c46_scope_context_plan import load,PROVIDERS,ART,FIELDS as EVAL_FIELDS
from c46_scope_context_plan import QUESTIONS
FIELDS={'item_id','fact_id','quote',*EVAL_FIELDS}
def valid(r,item):
    if not isinstance(r,dict) or set(r)!=FIELDS:return 'schema'
    if (r['item_id'],r['fact_id'])!=(item['item_id'],item['fact_id']):return 'binding'
    c,t,marker,fit,n,d,extra,q=(r[x] for x in (*EVAL_FIELDS,'quote'))
    if c not in ('P','M') or t not in ('S','C','U','NA') or marker not in ('C','G','M') or fit not in ('Y','W','NA') or extra not in ('Y','N','U') or n not in ('Y','W','M','U') or d not in ('Y','W','M','U'):return 'enum'
    if c=='M' and (t,marker,fit,n,d,q)!=('NA','M','NA','M','M',None):return 'M_contract'
    if c=='P' and (t=='NA' or fit=='NA' or not isinstance(q,str) or not q or q not in item['answer']):return 'P_contract_or_nonliteral'
    # Syntactic admissibility is separate from semantic accuracy; even an inconsistent marker/fit is a valid but potentially wrong vote.
    return None
def flattened(r):
    return {f:r[f] for f in EVAL_FIELDS}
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
        counts=Counter(planned=12,comparable=len(comparable),field_pairs=0,field_agree=0,exact_fields_agree=0)
        for _,fa,fb in comparable:
            counts['exact_fields_agree']+=fa==fb
            for f in fa:counts['field_pairs']+=1;counts['field_agree']+=fa[f]==fb[f]
        pairs[a+':'+b]=dict(counts)
    return dict(schema='methodology_c46_annotation_receipt_v1',manifest_sha256=sha(canonical(m)),groups=groups,pairs=pairs,rows=rows,planned_votes=36,qualifying_votes=sum(g['counts'].get('valid',0) for g in groups.values()),human_gold=False,scientific_acceptance=False,independence_claimed=False,imputed=False)