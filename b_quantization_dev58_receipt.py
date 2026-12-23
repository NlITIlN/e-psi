"""A bounded Q4/Q8 same-key raw comparison; missing responses remain missing."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
import b_report_identification_dev45_receipt as b45
from b_quantization_dev58_plan import PATH,build,load_rows,require,Q8,Q8_FILENAME
from run_b_quantization_dev58_windows import OUT
RECEIPT=PATH.parent/'v36_b_quantization_dev58_receipt.json'

def inputs():
    m=strict_json(PATH.read_bytes());require(m==build(),'manifest replay')
    old=b45.replay(b45.read(b45.PATH));base=next(x for x in old['runs'] if x['metadata']['model']=='8b')
    plan={r['dispatch_id']:r for r in b45.read(b45.PLAN) if r['model']=='8b'};keys={k['dispatch_id']:k for k in b45.read(b45.KEY)}
    return m,base,plan,keys

def comparison(base,plan,keys,new):
    rows=[];groups={};by={}
    for r in base['rows']:
        i=r['dispatch_id'];q=plan[i];k=keys[i];a=b45.outcome(r['parsed'],k);b=b45.outcome(new.get(i),k);pair=a['kind'] is not None and b['kind'] is not None
        item=dict(dispatch_id=i,state=q['state'],query=q['query'],seed=q['seed'],reference_exact=k['exact'],reference_grid=k['grid'],q4=a,q8=b,paired_qualified=pair,raw_equal=r['parsed']['text'].encode()==new[i]['text'].encode() if pair else None,mode_equal=a['kind']==b['kind'] if pair else None,semantic_equal=(a['kind'],a['value'])==(b['kind'],b['value']) if pair else None)
        rows.append(item);by[(q['state'],q['seed'],q['query'])]=item
        g=groups.setdefault(q['state'],Counter());g['planned']+=1;g['observed_q8']+=i in new;g['paired_qualified']+=pair;g['raw_equal']+=item['raw_equal'] is True;g['semantic_equal']+=item['semantic_equal'] is True
        for name,val in [('q4',a),('q8',b)]:
            g[name+'_mode_match']+=val['identification_match'] is True;g[name+'_strict']+=val['required_match'] is True;g[name+'_unresolved']+=val['required_match'] is None
    pairs=[]
    for state,seed in sorted({(x['state'],x['seed']) for x in rows}):
        a,b=(by[(state,seed,k)] for k in ('H','not H'));z=dict(state=state,seed=seed)
        for name in ('q4','q8'):
            h,n=a[name],b[name];v=F(h['value'])+F(n['value']) if h['kind']==n['kind']=='numeric' else None
            z[name]=dict(numeric_sum=str(v) if v is not None else None,required_pair_match=h['required_match'] and n['required_match'] if h['required_match'] is not None and n['required_match'] is not None else None)
        pairs.append(z)
    require(len(rows)==12 and len(pairs)==6,'comparison roster')
    return dict(rows=rows,groups={k:dict(v) for k,v in groups.items()},pairs=pairs,scientific_acceptance=False,independence_claimed=False,imputed=False)

def replay(d):
    m,base,plan,keys=inputs();q=load_rows()[2];meta=d['metadata'];require(d['manifest_sha256']==sha(PATH.read_bytes())==meta['manifest_sha256'] and meta['actual_model_file']==Q8_FILENAME and meta['model_sha256']==Q8,'actual model binding')
    require(meta['command']==m['q8_command'] and meta['runtime']==m['runtime'] and meta['grammar']==m['grammar'] and meta['historical_routing_alias']==q[0]['payload']['model'] and meta['planned']==12,'condition binding')
    require(meta['runner_sha256']==sha((PATH.parent.parent/'run_b_quantization_dev58_windows.py').read_bytes()),'runner identity')
    h=meta['header_comparison'];require(h['schema']=='v36_b58_gguf_header_compare_v1' and h['tensor_count']>0 and h['q4_tensor_types']!=h['q8_tensor_types'] and 'tokenizer.chat_template' in h['matched_metadata_keys'],'header comparison evidence')
    require([x['dispatch_id'] for x in d['rows']]==[x['dispatch_id'] for x in q[:len(d['rows'])]],'observed prefix')
    require(d['missing']==[x['dispatch_id'] for x in q[len(d['rows']):]],'missing roster')
    z={}
    for ask,event in zip(q,d['rows']):
        i=ask['dispatch_id'];require(event['request']==ask['payload'] and event['observation']['dispatch_id']==i and event['observation']['label']==ask['label'],'row binding')
        if event['http_error']:b45.unwire(event['http_error'])
        a=b45.parse(ask,event['observation'],b45.unwire(event['raw_http']) if event['raw_http'] else None);require(a==event['parsed'],'raw replay');z[i]=a
    require(d['observed']==len(z) and d['qualified']==sum(x['status']=='ok' for x in z.values()),'transport count')
    out=comparison(base,plan,keys,z);require(d['scientific_acceptance'] is False and d['model_training'] is False,'scope')
    if 'comparison' in d:require(d['comparison']==out,'comparison mismatch')
    return out

def collect():
    q=load_rows()[2];meta=strict_json((OUT/'metadata.json').read_bytes());require(strict_json((OUT/'plan.json').read_bytes())==q,'saved plan');obs=[];report=None
    if (OUT/'report.json').exists():
        report=strict_json((OUT/'report.json').read_bytes());obs=report['rows'];require(report['observed']==len(obs) and report['planned']==12 and report['not_observed']==[x['dispatch_id'] for x in q[len(obs):]],'report order')
    else:
        for x in q:
            f=OUT/(x['dispatch_id']+'-result.json')
            if not f.exists():break
            obs.append(strict_json(f.read_bytes()))
    events=[]
    for x,o in zip(q,obs):
        i=x['dispatch_id'];require(o==strict_json((OUT/(i+'-result.json')).read_bytes()),'captured observation')
        f=OUT/(i+'-http.json');raw=f.read_bytes() if f.exists() else None;e=OUT/(i+'-http-error.bin');err=e.read_bytes() if e.exists() else None
        events.append(dict(dispatch_id=i,request=x['payload'],observation=o,raw_http=b45.wire(raw) if raw is not None else None,http_error=b45.wire(err) if err is not None else None,parsed=b45.parse(x,o,raw)))
    d=dict(schema='v36_b58_quantization_receipt_v1',manifest_sha256=sha(PATH.read_bytes()),metadata=meta,rows=events,observed=len(events),qualified=sum(x['parsed']['status']=='ok' for x in events),missing=[x['dispatch_id'] for x in q[len(events):]],report_complete=report is not None,technical_stop=report['technical_stop'] if report else None,memory_guard=report['memory_guard'] if report else None,min_available_bytes=report['min_available_bytes'] if report else None,server_log_sha256=sha((OUT/'server.log').read_bytes()) if (OUT/'server.log').exists() else None,scientific_acceptance=False,model_training=False,independence_claimed=False)
    d['comparison']=replay(d);return d
if __name__=='__main__':
    d=collect();raw=canonical(d);RECEIPT.open('xb').write(raw);print(sha(raw),d['comparison']['groups'])
