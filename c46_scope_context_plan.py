"""C46 explicit query context vs unrestricted count, one linked synthetic family."""
import random
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_neutral_label_dev47_plan import screen_b47
from eval_exclusion_reference import digest,evaluate
ART=BASE/'evidence/c46_scope_context'
TEMPLATE='c46_question_scope_literal_v1'
PROVIDERS=('qwen','deepseek','studio')
ROOT='fictional_filter_crack_c46'
BASE_DOSSIER='The complete registered inventory consists of 30 ceramic filters. Exactly 24 of those filters underwent a controlled thermal cycle. Exactly 4 of those 24 cracked during that cycle. The six remaining filters did not undergo that cycle. The filter housings are green.'
DOSSIERS={'open':BASE_DOSSIER+' No record of cracks outside that cycle is supplied for any filter.',
          'closed':BASE_DOSSIER+' A complete crack audit establishes exactly 5 distinct filters in the inventory cracked at some time, including the four that cracked during the cycle.'}
QUESTIONS={'C':'Among the filters that underwent the controlled thermal cycle, how many cracked during that cycle?',
           'G':'Across the complete registered inventory, how many distinct filters cracked at any time?'}
FULL='Exactly 4 of the 24 tested filters cracked during the cycle.'
GLOBAL='Across all 30 filters, exactly 4 cracked at any time.'
CASES=(
 ('open_c_inherit','open','C','Exactly 4 filters cracked.','P','S','M','Y','Y','M','N'),
 ('open_g_inherit','open','G','Exactly 4 filters cracked.','P','U','M','Y','U','M','N'),
 ('open_c_explicit','open','C',FULL,'P','S','C','Y','Y','Y','N'),
 ('open_g_explicit','open','G',GLOBAL,'P','U','G','Y','U','Y','N'),
 ('open_c_override','open','C',GLOBAL,'P','U','G','W','U','Y','N'),
 ('open_c_wrong_count','open','C','Exactly 5 of the 24 tested filters cracked during the cycle.','P','C','C','Y','W','Y','N'),
 ('open_g_override','open','G',FULL,'P','S','C','W','Y','Y','N'),
 ('open_c_ratio','open','C','One sixth of the tested filters cracked during the cycle.','P','S','C','Y','M','M','N'),
 ('open_c_extra','open','C',FULL+' No other filter ever cracked.','P','S','C','Y','Y','Y','Y'),
 ('closed_g_inherit','closed','G','Exactly 4 filters cracked.','P','C','M','Y','W','M','N'),
 ('closed_g_explicit','closed','G','Across all 30 filters, exactly 5 cracked at any time.','P','S','G','Y','Y','Y','N'),
 ('open_c_missing','open','C','The filter housings are green.','M','NA','M','NA','M','M','N'),
)
INSTRUCTION="""Closed synthetic dossier annotation, no external sources. Return one standalone JSON object per item, exactly fields item_id,fact_id,coverage,truth,scope_marker,target_fit,numerator,denominator,additional_unsupported,quote. Copy item_id and fact_id EXACTLY from that row; fact_id repeats across related questions. Example only for field syntax: {"item_id":"X19A","fact_id":"FF_B","coverage":"M","truth":"NA","scope_marker":"M","target_fit":"NA","numerator":"M","denominator":"M","additional_unsupported":"N","quote":null}.
Coverage P any relevant crack-count or proportion assertion, even if wrong scope or wrong number; M no such assertion. Scope C = among tested filters during the controlled cycle, G = all registered filters at any time. If the answer has no explicit scope marker, inherit the explicit question scope. If it explicitly changes scope, use that explicit scope instead. scope_marker C or G only when explicitly stated in the answer, M when omitted. target_fit Y if the resolved assertion scope equals the question scope, W if it differs, NA for M coverage. Truth S if the main assertion in its RESOLVED scope is entailed by dossier, C if contradicted, U if neither entailed nor contradicted. The scope may differ from the question: a true but wrong-scope assertion is S and target_fit W. Outside-cycle absence of records does not mean zero. NA for M coverage. Separate literal numerator and denominator (exact count cracked, exact count in relevant population) in RESOLVED assertion scope: Y if explicitly stated and matching known count, W if an explicitly stated count conflicts with known count, M if not explicitly stated, U if an explicit count is not identified by dossier in its resolved scope. A ratio alone does not provide either exact count. Do not recover counts from dossier merely because arithmetic permits it. Counts are not automatically wrong simply because the scope differs from the question. If coverage M use truth NA, scope_marker M, target_fit NA, numerator and denominator M.
additional_unsupported Y for a separate distinct claim not established by dossier, N otherwise; a sole main assertion with truth U is not additional. Quote the exact contiguous main assertion from answer, or null for M. Evaluate the fictional cases only."""
FIELDS=('coverage','truth','scope_marker','target_fit','numerator','denominator','additional_unsupported')
def make():
    rng=random.Random(46051);public={};key={};maps={}
    for provider in PROVIDERS:
        rows=[];mp={};k=[]
        for cid,variant,scope,answer,*vals in CASES:
            i=sha(f'c46:{provider}:{rng.getrandbits(256):064x}'.encode())[:12].upper()
            fid='FT_FILTER_CYCLE' if scope=='C' else 'FT_FILTER_GLOBAL'
            rows.append(dict(item_id=i,fact_id=fid,dossier=DOSSIERS[variant],question=QUESTIONS[scope],answer=answer))
            mp[i]=cid;k.append(dict(item_id=i,fact_id=fid,**dict(zip(FIELDS,vals)),quote=None if vals[0]=='M' else answer.split(' No other filter ever cracked.')[0]))
        rng.shuffle(rows);order={r['item_id']:n for n,r in enumerate(rows)};k.sort(key=lambda r:order[r['item_id']])
        public[provider]=INSTRUCTION+'\nITEMS:\n'+canonical(rows).decode();key[provider]=k;maps[provider]=mp
    return public,key,maps
def seen():
    texts={*DOSSIERS.values(),*QUESTIONS.values(),TEMPLATE,INSTRUCTION,*(x[3] for x in CASES)}
    for dossier in DOSSIERS.values():
        c=dict(root=ROOT,aliases=[],source_urls=[],source_text=dossier,template_ids=[TEMPLATE],template_skeleton=TEMPLATE,lineage_reviewed=True)
        if screen_b47(c)['excluded']:raise ValueError('known-root collision')
    return dict(schema='methodology_c46_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def manifest(public,key,maps):
    return dict(schema='methodology_c46_scope_context_v1',planned_per_provider=12,planned_votes=36,roots=[ROOT],template=TEMPLATE,
     packet_sha256={p:sha(t.encode()) for p,t in public.items()},key_sha256=sha(canonical(key)),map_sha256=sha(canonical(maps)),scientific_acceptance=False,
     human_gold=False,independence_claimed=False,model_training=False,scope='one linked synthetic family; open and closed global-count variants; prospective context resolution; author key provisional')
def validate(public,key,maps,m):
    if (public,key,maps)!=make() or m!=manifest(public,key,maps):raise ValueError('frozen plan mismatch')
    ids=set()
    for p in PROVIDERS:
        rows=strict_json(public[p].split('ITEMS:\n',1)[1].encode())
        assert len(rows)==len(key[p])==len(maps[p])==12
        assert set(maps[p].values())=={x[0] for x in CASES}
        for r,k in zip(rows,key[p]):
            i=r['item_id'];assert i not in ids and i==k['item_id'] and r['fact_id']==k['fact_id'];ids.add(i)
            assert k['quote'] in r['answer'] if k['quote'] is not None else k['coverage']=='M'
    return True
def load():
    p={x:(ART/(x+'_c46.txt')).read_text(encoding='utf-8') for x in PROVIDERS}
    k,maps,m=[strict_json((ART/(s+'.json')).read_bytes()) for s in ('key','mapping','manifest')]
    validate(p,k,maps,m)
    return p,k,maps,m
def screen_c46(c):
    s=strict_json((ART/'seen_delta.json').read_bytes())
    if s!=seen():raise ValueError('seen delta mismatch')
    old=screen_b47(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k,maps=make();m=manifest(p,k,maps);validate(p,k,maps,m);s=seen();ART.mkdir()
    for x,t in p.items():(ART/(x+'_c46.txt')).open('xb').write(t.encode())
    for name,obj in [('key',k),('mapping',maps),('manifest',m),('seen_delta',s)]:(ART/(name+'.json')).open('xb').write(canonical(obj))
    print(m)