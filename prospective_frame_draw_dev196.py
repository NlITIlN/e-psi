"""Synthetic, prospective finite-frame sampling contract; never scientific admission.
Exact combinadic rank and rejection sampling conditional on externally verified fair bits.
Do not choose entropy, strata or eligible rows after seeing outcomes.
"""
from fractions import Fraction as F
from math import comb
import hashlib,itertools,json

SCOPE='method-development/evaluation only; fictional technical sampling fixture'
FIELDS={'family_id','component_id','source_sha256','version','stratum','seen','rights','provenance','reference_plan','disposition'}

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def sha(v):return hashlib.sha256(canonical(v)).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)

def freeze(rows,quotas,target='descriptive finite frame',max_attempts=4):
    """All rows are invented; component-level unit. Unknown status blocks entire draw.
    May exclude seen/rights-denied rows when the reason was fixed before outcome.
    A later changed frame must have a new digest, not a silently amended roster.
    """
    require(target=='descriptive finite frame','unsupported estimand')
    require(type(max_attempts) is int and max_attempts>0,'predeclared rejection cap')
    require(type(rows) is list and rows and isinstance(quotas,dict) and quotas,'frame required')
    normalized=[];ids=set();components=set();hashes=set()
    for row in rows:
        require(isinstance(row,dict) and set(row)==FIELDS,'schema/no outcomes or labels')
        x=dict(row)
        for k in ('family_id','component_id','version','stratum'):
            require(isinstance(x[k],str) and x[k].startswith('fictional-'),'fictional-only IDs')
        require(isinstance(x['source_sha256'],str) and len(x['source_sha256'])==64 and all(y in '0123456789abcdef' for y in x['source_sha256']),'digest')
        require(x['family_id'] not in ids and x['component_id'] not in components and x['source_sha256'] not in hashes,'duplicate family/component/source')
        ids.add(x['family_id']);components.add(x['component_id']);hashes.add(x['source_sha256'])
        require(type(x['seen']) is bool and x['rights'] in ('permitted','denied','unknown') and x['provenance'] in ('verified','unknown') and x['reference_plan'] in ('fixed','unknown'),'eligibility state')
        require(x['rights']!='unknown' and x['provenance']!='unknown' and x['reference_plan']!='unknown','unknown eligibility')
        allowed=not x['seen'] and x['rights']=='permitted'
        require(x['disposition']==('eligible' if allowed else 'excluded'),'disposition mismatch')
        normalized.append(x)
    normalized.sort(key=lambda x:x['family_id'])
    strata={s:sorted(x['family_id'] for x in normalized if x['disposition']=='eligible' and x['stratum']==s) for s in sorted({x['stratum'] for x in normalized if x['disposition']=='eligible'})}
    require(set(quotas)==set(strata),'eligible strata quotas mismatch')
    for s,ids in strata.items():require(type(quotas[s]) is int and 0<quotas[s]<=len(ids),'positive fixed quota')
    payload=dict(scope=SCOPE,target=target,max_attempts=max_attempts,rows=normalized,quotas=dict(sorted(quotas.items())),eligible_strata=strata,scientific_admission=False,independence_verified=False,actual_source_use=False)
    return dict(payload=payload,sha256=sha(payload))

def unrank(items,n,rank):
    """Lexicographic k-subset unranking; each rank 0..C(N,n)-1 unique."""
    N=len(items);require(len(set(items))==N and type(n) is int and 0<=n<=N and type(rank) is int and 0<=rank<comb(N,n),'rank domain')
    selected=[];j=0;left=n
    while left:
        block=comb(N-j-1,left-1)
        if rank<block:selected.append(items[j]);left-=1
        else:rank-=block
        j+=1
    require(rank==0,'unranking residue');return tuple(selected)

def draw_rank(bits,M,max_attempts):
    require(type(M) is int and M>0 and type(max_attempts) is int and max_attempts>0,'draw domain')
    require(isinstance(bits,str) and all(x in '01' for x in bits),'bit transcript')
    k=(M-1).bit_length();consumed=0;attempts=[]
    if k==0:return dict(rank=0,consumed=0,attempts=[0],status='selected')
    for _ in range(max_attempts):
        if consumed+k>len(bits):return dict(rank=None,consumed=consumed,attempts=attempts,status='entropy_exhausted')
        u=int(bits[consumed:consumed+k],2);consumed+=k;attempts.append(u)
        if u<M:return dict(rank=u,consumed=consumed,attempts=attempts,status='selected')
    return dict(rank=None,consumed=consumed,attempts=attempts,status='rejection_cap')

def replay(frame,bits,frame_sha):
    require(isinstance(frame,dict) and set(frame)=={'payload','sha256'},'frame schema')
    require(frame['sha256']==frame_sha==sha(frame['payload']),'frame pin')
    p=frame['payload'];max_attempts=p['max_attempts'];require(freeze(p['rows'],p['quotas'],p['target'],max_attempts)==frame,'frame revalidation')
    require(isinstance(bits,str) and all(x in '01' for x in bits),'bit transcript')
    outcomes=[];offset=0;stopped=False
    for s,items in p['eligible_strata'].items():
        n=p['quotas'][s];M=comb(len(items),n);r=draw_rank(bits[offset:],M,max_attempts);offset+=r['consumed']
        record=dict(stratum=s,N=len(items),n=n,subset_count=M,conditional_inclusion_probability=str(F(n,len(items))),**r)
        record['subset']=list(unrank(items,n,r['rank'])) if r['rank'] is not None else None;outcomes.append(record)
        if r['rank'] is None:stopped=True;break
    return dict(scope=SCOPE,frame_sha256=frame_sha,entropy_sha256=sha(bits),max_attempts=max_attempts,draws=outcomes,total_consumed=offset,selection=None if stopped else [x for rec in outcomes for x in rec['subset']],status='incomplete_no_partial_sample' if stopped else 'complete_fictional_replay',fair_independent_bits_verified=False,independence_verified=False,actual_source_use=False,scientific_admission=False,calibration_access=False,holdout_access=False,model_training=False)

def fixture():
    rows=[]
    for i in range(10):
        s='fictional-alpha' if i<6 else 'fictional-beta'
        seen=i==5;denied=i==9
        rows.append(dict(family_id=f'fictional-family-{i:02}',component_id=f'fictional-component-{i:02}',source_sha256=sha(['fictional-content',i]),version='fictional-edition-1',stratum=s,seen=seen,rights='denied' if denied else 'permitted',provenance='verified',reference_plan='fixed',disposition='excluded' if seen or denied else 'eligible'))
    return freeze(rows,{'fictional-alpha':2,'fictional-beta':2})

def report():
    frame=fixture();bits='1111000101' # Synthetic preselected string, NOT random entropy.
    result=replay(frame,bits,frame['sha256']);failed=replay(frame,'1111111111111111',frame['sha256'])
    require(result['status']=='complete_fictional_replay' and failed['selection'] is None,'fixture')
    return dict(frame=frame,successful_example=replay(frame,bits,frame['sha256']),failed_example=failed,example_bits=bits,failed_example_bits='1111111111111111',scientific_actual_n=0,randomness_assertion='none; a toy deterministic bit transcript, not proof of actual independent fair bits',source_dispatch=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
