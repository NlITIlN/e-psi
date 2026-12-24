"""Fictional rehearsal of detached reference review and adjudication.
Not real human gold; not a model-under-test scoring or source dispatch API.
"""
import hashlib,json

SCOPE='method-development/evaluation only; invented reference protocol fixture'
LABELS={'supported','contradicted','unsupported','invalid_dossier','undetermined'}
REF_ROLES=('fictional-reference-1','fictional-reference-2')
ADVISOR_ROLES=('fictional-machine-1','fictional-machine-2')
ADJ_ROLE='fictional-adjudicator'

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def sha(x):return hashlib.sha256(canonical(x)).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)

def plan(cases):
    require(isinstance(cases,list) and cases,'case roster')
    seen=set();rows=[]
    for c in cases:
        require(isinstance(c,dict) and set(c)=={'case_id','component_id','version','source','claim'},'no keys or model outputs')
        require(all(isinstance(c[k],str) and c[k].strip() for k in c),'text required')
        require(all(c[k].startswith('fictional-') for k in ('case_id','component_id','version')),'fictional IDs only')
        require(c['case_id'] not in seen,'duplicate case');seen.add(c['case_id']);rows.append(dict(c))
    rows.sort(key=lambda c:c['case_id'])
    payload=dict(scope=SCOPE,rows=rows,roles={**{k:'fictional_reference_role' for k in REF_ROLES},**{k:'fictional_machine_advisor' for k in ADVISOR_ROLES},ADJ_ROLE:'fictional_adjudicator_role'},policy='two detached reference roles; agreement is provisional; disagree only after lock; no advisor votes as reference; missing/undetermined remain unresolved',scientific_admission=False,human_reference=False)
    return dict(payload=payload,sha256=sha(payload))

def verified_plan(p):
    require(isinstance(p,dict) and set(p)=={'payload','sha256'},'plan schema')
    require(sha(p['payload'])==p['sha256'] and plan(p['payload']['rows'])==p,'plan hash/revalidation')
    return p['payload']

def packet(p,case_id,role):
    spec=verified_plan(p);require(role in REF_ROLES+ADVISOR_ROLES,'detached reviewer only')
    rows=[c for c in spec['rows'] if c['case_id']==case_id];require(len(rows)==1,'case')
    c=rows[0];payload=dict(scope=SCOPE,plan_sha256=p['sha256'],case_id=case_id,role=role,source=c['source'],source_text_sha256=sha(c['source']),version=c['version'],claim=c['claim'],instruction='Classify the claim against the supplied source and give exact character-offset evidence, or explicit uncertainty; do not infer missing facts. No external tools, key or other reviewer response.')
    return dict(payload=payload,sha256=sha(payload))

def validate_evidence(source,label,anchors,reason):
    require(label in LABELS and isinstance(reason,str) and reason.strip(),'label/rationale')
    require(isinstance(anchors,list),'anchor list')
    seen=set()
    for a in anchors:
        require(isinstance(a,dict) and set(a)=={'start','end','quote'},'anchor schema')
        i,j=a['start'],a['end'];require(type(i) is int and type(j) is int and 0<=i<j<=len(source) and isinstance(a['quote'],str) and source[i:j]==a['quote'],'exact code-point quote')
        require((i,j) not in seen,'duplicate anchor');seen.add((i,j))
    if label in {'supported','contradicted'}:require(bool(anchors),'positive source anchor required')

def make_review(p,case_id,role,label,anchors,reason):
    pkt=packet(p,case_id,role);validate_evidence(pkt['payload']['source'],label,anchors,reason)
    payload=dict(case_id=case_id,role=role,packet_sha256=pkt['sha256'],label=label,anchors=anchors,reason=reason)
    return dict(payload=payload,sha256=sha(payload))

def lock_reviews(p,reviews):
    spec=verified_plan(p);require(isinstance(reviews,list),'review list');seen=set();kept=[]
    for r in reviews:
        require(isinstance(r,dict) and set(r)=={'payload','sha256'} and sha(r['payload'])==r['sha256'],'review hash')
        q=r['payload'];require(set(q)=={'case_id','role','packet_sha256','label','anchors','reason'},'review schema')
        key=(q['case_id'],q['role']);require(key not in seen,'no replacement or multiple votes');seen.add(key)
        require(make_review(p,q['case_id'],q['role'],q['label'],q['anchors'],q['reason'])==r,'packet or anchor mismatch');kept.append(r)
    kept.sort(key=lambda r:(r['payload']['case_id'],r['payload']['role']))
    payload=dict(plan_sha256=p['sha256'],reviews=kept,missing=[[c['case_id'],role] for c in spec['rows'] for role in REF_ROLES+ADVISOR_ROLES if (c['case_id'],role) not in seen],human_reference=False)
    return dict(payload=payload,sha256=sha(payload))

def triage(p,locked):
    spec=verified_plan(p);require(isinstance(locked,dict) and set(locked)=={'payload','sha256'} and lock_reviews(p,locked['payload']['reviews'])==locked,'locked review hash/revalidation')
    result=[]
    for case in spec['rows']:
        cid=case['case_id'];found={r['payload']['role']:r for r in locked['payload']['reviews'] if r['payload']['case_id']==cid}
        refs=[found[k] for k in REF_ROLES if k in found];advisors=[found[k]['payload']['label'] for k in ADVISOR_ROLES if k in found];l=[r['payload']['label'] for r in refs]
        if len(l)<2:state='missing_reference_review';provisional=None
        elif 'undetermined' in l:state='unresolved_reference_uncertainty';provisional=None
        elif l[0]!=l[1]:state='disagreement';provisional=None
        elif l[0]=='invalid_dossier':state='invalid_dossier_requires_scope_review';provisional=None
        else:state='detached_agreement_provisional';provisional=l[0]
        result.append(dict(case_id=cid,state=state,preliminary_label=provisional,reference_review_sha256=[r['sha256'] for r in refs],reference_labels=l,advisor_labels=advisors,human_gold=False))
    return result

def adjudication_packet(p,locked,case_id):
    rows=triage(p,locked);case=next((x for x in rows if x['case_id']==case_id),None);require(case is not None and case['state']=='disagreement','only complete detached disagreement goes to adjudication')
    c=next(x for x in p['payload']['rows'] if x['case_id']==case_id)
    # The adjudicator may inspect both reference reports after lock, never advisor votes.
    raw=[r for r in locked['payload']['reviews'] if r['sha256'] in case['reference_review_sha256']]
    payload=dict(scope=SCOPE,plan_sha256=p['sha256'],locked_sha256=locked['sha256'],case_id=case_id,role=ADJ_ROLE,source=c['source'],version=c['version'],claim=c['claim'],reference_reviews=raw,instruction='Resolve by evidence and rubric, not vote count; retain undetermined if necessary. No model outputs or advisor votes.')
    return dict(payload=payload,sha256=sha(payload))

def make_adjudication(p,locked,case_id,label,anchors,reason):
    pkt=adjudication_packet(p,locked,case_id);validate_evidence(pkt['payload']['source'],label,anchors,reason)
    payload=dict(case_id=case_id,role=ADJ_ROLE,packet_sha256=pkt['sha256'],label=label,anchors=anchors,reason=reason)
    return dict(payload=payload,sha256=sha(payload))

def resolve(p,locked,adjudications,expected_locked_sha):
    require(isinstance(locked,dict) and locked.get('sha256')==expected_locked_sha,'external frozen review pin')
    require(isinstance(adjudications,list),'adjudication list')
    rows=triage(p,locked);seen=set();matched={}
    for a in adjudications:
        require(isinstance(a,dict) and set(a)=={'payload','sha256'} and sha(a['payload'])==a['sha256'],'adjudication hash');q=a['payload'];require(set(q)=={'case_id','role','packet_sha256','label','anchors','reason'},'adjudication schema');cid=q['case_id'];require(cid not in seen,'no adjudication replacement');seen.add(cid)
        require(make_adjudication(p,locked,cid,q['label'],q['anchors'],q['reason'])==a,'adjudication packet mismatch');matched[cid]=a
    for row in rows:
        a=matched.get(row['case_id']);row['adjudication_sha256']=a['sha256'] if a else None
        if a:
            l=a['payload']['label'];row['state']='adjudicated_provisional' if l not in ('undetermined','invalid_dossier') else 'adjudication_unresolved';row['preliminary_label']=l if row['state']=='adjudicated_provisional' else None
    return dict(scope=SCOPE,plan_sha256=p['sha256'],locked_sha256=locked['sha256'],cases=rows,scientific_admission=False,human_reference=False,independence_verified=False,blinding_verified=False,model_training=False,calibration_access=False,holdout_access=False)

def fixture():
    source='Fictional table: category A reports 12 estimated units. No method is specified.';claims=['The value is 12 estimated units.','The method used a census.','The value is 21 units.','The value is 12 units.','The source provides no method.']
    p=plan([dict(case_id=f'fictional-case-{i}',component_id='fictional-component-1',version='fictional-v1',source=source,claim=c) for i,c in enumerate(claims)])
    text='12 estimated units';start=source.index(text);anch=[dict(start=start,end=start+len(text),quote=text)];reviews=[]
    labels={0:('supported','supported'),1:('unsupported','contradicted'),2:('contradicted','undetermined'),3:('supported',None),4:('invalid_dossier','invalid_dossier')}
    for i,ls in labels.items():
        for role,label in zip(REF_ROLES,ls,strict=True):
            if label:reviews.append(make_review(p,f'fictional-case-{i}',role,label,anch if label in ('supported','contradicted') else [],'synthetic rationale, not a human judgment'))
        for role in ADVISOR_ROLES:reviews.append(make_review(p,f'fictional-case-{i}',role,'supported',anch,'synthetic advisor assertion'))
    locked=lock_reviews(p,reviews);adjud=[make_adjudication(p,locked,'fictional-case-1','unsupported',[],'hypothetical missing method permits multiple possibilities; no positive evidence')]
    return dict(plan=p,locked=locked,adjudications=adjud,resolved=resolve(p,locked,adjud,locked['sha256']),scientific_actual_n=0,source_dispatch=False)
if __name__=='__main__':print(json.dumps(fixture(),sort_keys=True,indent=2))
