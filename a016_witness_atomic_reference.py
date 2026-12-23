"""A016 pre-read strict JSONL and field-specific conformance diagnostics."""
from collections import Counter,defaultdict
from a016_witness_atomic_candidate import verify
from b_runner_dev01 import strict_json
FIELDS=('coverage','truth','literal','unique','sufficient')
def valid(o):
    if set(o)!={'id',*FIELDS}:return False
    c,t,v,u,s=[o[k] for k in FIELDS]
    return (c=='P' and t in ('S','C','U') or c=='M' and t=='NA') and (
        v=='Y' and (u=='Y' and s in ('Y','N') or u=='N' and s=='NA') or
        v in ('N','NA') and u==s=='NA')
def analyze(texts):
    d,p,_,_=verify();rows=[];per={};errors={};by=defaultdict(list)
    if set(texts)-set(p):raise ValueError('unknown provider')
    for provider,packet in p.items():
        mp=packet['private_map'];obs=defaultdict(list);err=[]
        for i,line in enumerate(texts.get(provider,'').splitlines(),1):
            if not line.strip():continue
            try:o=strict_json(line.encode())
            except (TypeError,ValueError):err.append([i,'invalid_json']);continue
            if type(o)!=dict or not isinstance(o.get('id'),str) or o['id'] not in mp:
                err.append([i,'unplanned']);continue
            obs[o['id']].append(o)
        counts=Counter(planned=len(mp),observed=0,qualified=0,all_match=0,**{f+'_match':0 for f in FIELDS})
        for i,case in mp.items():
            items=obs[i];o=items[0] if len(items)==1 else None
            if len(items)>1:err.append([i,'duplicate'])
            yes=bool(o and valid(o));k=d['author_key'][case]
            counts['observed']+=bool(items);counts['qualified']+=yes
            matches={f:o[f]==k[f] for f in FIELDS} if yes else None
            if yes:
                counts['all_match']+=all(matches.values())
                for f,m in matches.items():counts[f+'_match']+=m
            row=dict(provider=provider,case=case,raw_observations=items,qualified=yes,author_key=k,match=matches);rows.append(row);by[case].append(row)
        per[provider]=dict(counts);errors[provider]=err
    paired={}
    for i,a in enumerate(p):
        for b in list(p)[i+1:]:
            c=Counter(comparable=0,all_agree=0,**{f+'_agree':0 for f in FIELDS})
            for rr in by.values():
                pair={r['provider']:r for r in rr};x=pair[a];y=pair[b]
                if not(x['qualified'] and y['qualified']):continue
                c['comparable']+=1
                match={f:x['raw_observations'][0][f]==y['raw_observations'][0][f] for f in FIELDS}
                c['all_agree']+=all(match.values())
                for f,m in match.items():c[f+'_agree']+=m
            paired[a+':'+b]=dict(c)
    return dict(schema='methodology_a016_witness_pre_read_v1',per_provider=per,errors=errors,paired=paired,rows=rows,
                author_key_provisional=True,scientific_acceptance=False,model_training=False,human_gold=False)