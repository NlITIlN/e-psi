"""Join prospective C receipts only after provider labels were independently frozen."""
import json,hashlib
from pathlib import Path
from collections import Counter
from c_rubric_prospective import validate
ROOT=Path(__file__).parent/'evidence'
FIELDS=('coverage','fidelity','retained')
ALLOWED=({'present','absent'},{'supported','contradicted','unresolved','not_applicable'},{'yes','no','unclear'})
FROZEN='7f5ec2852804b9516ee53a7720698246396956ab'

def parse_receipt(text,rows):
    seen={}; expected={r['id']:r for r in rows}
    for line in text.splitlines():
        if not line.strip(): continue
        ident,c,f,r,q,reason=map(str.strip,line.split('|',5))
        if ident not in expected or ident in seen or any(v not in a for v,a in zip((c,f,r),ALLOWED)): raise ValueError('bad receipt')
        quote_ok=(q=='NONE' if c=='absent' else q!='NONE' and q in expected[ident]['answer'])
        seen[ident]=dict(coverage=c,fidelity=f,retained=r,quote=q,quote_valid=quote_ok,reason=reason)
    if set(seen)!=set(expected): raise ValueError('missing rows')
    return seen

def analyze():
    pkt=json.loads((ROOT/'v36_c_rubric_prospective_2026-12-22.json').read_bytes()); validate(pkt)
    hashes={}; bycase={i:{} for i in range(len(pkt['author_key']))}
    for provider,p in pkt['provider_payload'].items():
        raw=(ROOT/f'v36_c_rubric_{provider}_2026-12-22.txt').read_bytes(); hashes[provider]=hashlib.sha256(raw).hexdigest()
        for ident,row in parse_receipt(raw.decode('utf-8-sig'),p['rows']).items(): bycase[pkt['private_mapping'][ident]][provider]=row
    r=[]
    for i,rec in enumerate(pkt['author_key']):
        votes=bycase[i]; r.append(dict(author=rec,providers=votes,disputed=[k for k in FIELDS if len({v[k] for v in votes.values()})!=1],quote_problems=[p for p,v in votes.items() if not v['quote_valid']]))
    return dict(frozen_commit=FROZEN,hashes=hashes,scope='technical_authored_fixture',human_gold=False,agreement={k:sum(k not in x['disputed'] for x in r) for k in FIELDS},quote_ok=sum(v['quote_valid'] for x in r for v in x['providers'].values()),author_match={p:{k:sum(x['providers'][p][k]==x['author'][k] for x in r) for k in FIELDS} for p in pkt['provider_payload']},rows=r)

if __name__=='__main__':
    d=analyze(); (ROOT/'v36_c_rubric_comparison_2026-12-22.json').write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n',encoding='utf8'); print({k:d[k] for k in ('agreement','quote_ok','author_match')}); print([(x['author']['family'],x['author']['answer'],x['disputed']) for x in d['rows'] if x['disputed']])
