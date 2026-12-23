"""C44 transport/annotation receipt diagnostic, not adjudication or scientific score."""
import json, sys, collections, hashlib
from pathlib import Path
KEYS={'id','fact','coverage','retention','quote'}
def unique_pairs(items):
    result={}
    for k,v in items:
        if k in result: raise ValueError(f'duplicate key {k}')
        result[k]=v
    return result
def load_roster(path):
    packet=Path(path).read_text(encoding='utf-8')
    data=json.loads(packet.split('ITEMS:\n',1)[1])
    roster={(x['id'],f['id']): (x['answer'],idx,f['source']) for idx,x in enumerate(data) for f in x['facts']}
    assert len(roster)==64
    return roster
def receipt(packet,raw):
    roster=load_roster(packet)
    text=Path(raw).read_text(encoding='utf-8')
    rows=collections.defaultdict(list); unparsed=[]
    for i,line in enumerate(text.splitlines(),1):
        if not line.strip(): continue
        try:
            row=json.loads(line,object_pairs_hook=unique_pairs)
            if not isinstance(row,dict): raise ValueError('not object')
            k=(row.get('id'),row.get('fact'))
            if k not in roster: raise ValueError('unexpected id/fact')
            rows[k].append(row)
        except (ValueError,TypeError) as e:
            unparsed.append({'line':i,'reason':str(e)})
    states=[]; valid=[]
    for (id,fact),(answer,idx,source) in roster.items():
        rr=rows[(id,fact)]
        reason=None; quote_unique=None
        if len(rr)!=1: reason='missing' if not rr else 'duplicate slot'
        else:
            r=rr[0]; c=r.get('coverage'); v=r.get('retention'); q=r.get('quote')
            if set(r)!=KEYS or c not in ('P','M','U') or v not in ('Y','N','U'): reason='schema'
            elif c=='M' and (q is not None or v!='N'): reason='M contract'
            elif c=='P' and (not isinstance(q,str) or not q or q not in answer): reason='P quote not literal'
            elif c=='U' and q is not None and (not isinstance(q,str) or not q or q not in answer): reason='U quote not literal'
            elif q is not None: quote_unique=answer.count(q)==1
        if not reason: valid.append(rr[0])
        states.append({'id':id,'fact':fact,'valid':reason is None,'reason':reason,'literal_quote_unique':quote_unique,'row':rr[0] if len(rr)==1 else None})
    counts=collections.Counter(r['retention'] for r in valid)
    return {'planned':64,'valid':len(valid),'invalid_reasons':dict(collections.Counter(s['reason'] for s in states if s['reason'])),'unparsed':unparsed,'retention':dict(counts),'retention_bounds':[counts['Y'],64-counts['N']],'raw_sha256':hashlib.sha256(Path(raw).read_bytes()).hexdigest(),'states':states,'note':'Counts are reviewer-specific; unknown/invalid/missing are not N; literal quote uniqueness is diagnostic, not a gate. Semantic adequacy requires separate review.'}
if __name__=='__main__':
    print(json.dumps(receipt(sys.argv[1],sys.argv[2]),ensure_ascii=False,indent=2))
