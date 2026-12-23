"""Independent receipt replay after paired Dev66 generation; no imputations."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import argparse
import b_quantization_dev66_cuda_generation as d
import b_report_identification_dev45_receipt as b45
from b_quantization_dev65_cuda_receipt import wire,unwire
p=d.p;req=p.require
PIN='c1b71b010b3028fc61af2c4582a69e024af87a3403cdd03a9fda0b2b037197d4'
OUT=p.REPO/'evidence/v36_b66_cuda_generation_receipt.json'

def load_json(f):return p.strict_json(f.read_bytes())
def keys():
 old=load_json(p.REPO/'evidence/v36_b_quantization_dev58_manifest.json');raw=b45.KEY.read_bytes();req(p.sha(raw)==old['baseline_key_sha256'],'original key pin');k=p.strict_json(raw);return {x['dispatch_id']:x for x in k}
def arm(tag):
 root=d.ROOT/tag;report=load_json(root/'report.json');meta=load_json(root/'metadata.json');plan=load_json(root/'plan.json');rows=[]
 for i in report['attempted']:
  def grab(s):
   f=root/(i+s);return wire(f.read_bytes()) if f.exists() else None
  rows.append(dict(dispatch_id=i,request=grab('-request.json'),render=grab('-render.json'),http=grab('-http.json'),http_error=grab('-http-error.bin'),result=grab('-result.json')))
 props=root/'effective_props.json';return dict(tag=tag,report=report,metadata=meta,plan=plan,rows=rows,report_raw=wire((root/'report.json').read_bytes()),metadata_raw=wire((root/'metadata.json').read_bytes()),plan_raw=wire((root/'plan.json').read_bytes()),props_raw=wire(props.read_bytes()) if props.exists() else None,server_log=wire((root/'server.log').read_bytes()))
def replay_arm(a,m):
 tag=a['tag'];r=a['report'];meta=a['metadata'];module,kind,plan,_,_=p.load_rows();expected=d.aux(tag)['report']['rows'];req(tag in d.ARM_ORDER and r['tag']==meta['tag']==tag and r['manifest_sha256']==meta['manifest_sha256']==PIN,'tag/pin')
 req(p.strict_json(unwire(a['report_raw']))==r and p.strict_json(unwire(a['metadata_raw']))==meta and p.strict_json(unwire(a['plan_raw']))==a['plan']==plan,'raw plan/report')
 req(meta['model_sha256']==m['model_hashes'][tag] and meta['command']==m['commands'][tag] and p.gate(meta['host_preload_bytes'],meta['gpu_preload']),'artifact/guard')
 req(meta['scientific_acceptance'] is False and r['scientific_acceptance'] is False and r['independence_claimed'] is False and r['model_training'] is False,'scope')
 req(meta['device_discovery']['receipt']['verified'] is True,'positive device')
 ids=[x['dispatch_id'] for x in plan];att=r['attempted'];rr=r['rows'];req(att==ids[:len(att)] and r['not_attempted']==ids[len(att):] and r['planned']==12 and r['observed']==r['qualified']==len(rr)<=len(att)<=12,'census')
 req([x['dispatch_id'] for x in a['rows']]==att and [x['dispatch_id'] for x in rr]==att[:len(rr)],'ordering')
 if len(att):
  req(a['props_raw'] and p.strict_json(unwire(a['props_raw']))==d.aux(tag)['effective_props'],'effective props');req('model loaded' in unwire(a['server_log']).decode('utf-8','replace'),'server ready')
 qualified={}
 for j,x in enumerate(a['rows']):
  row=plan[j];i=row['dispatch_id'];req(unwire(x['request'])==p.canonical(row['payload']) and p.strict_json(unwire(x['render']))==expected[j],'request/render exact')
  if j<len(rr):
   raw=unwire(x['http']);o=d.check_wire(row,raw,expected[j]['token_count'],kind,module);rec=p.strict_json(unwire(x['result']));req(rec==rr[j] and rec['parsed']==o and rec['raw_sha256']==p.sha(raw),'raw result binding');qualified[i]=o
  else:
   if x['http']:unwire(x['http'])
   if x['http_error']:unwire(x['http_error'])
   req(x['result'] is None,'unqualified result mismatch')
 if r['error'] is None and not r['resource_guard']:
  req(len(rr)==12,'complete report');req(r['min_host_bytes']>=m['guards']['host_cutoff_bytes'] and r['min_gpu_mib']>=m['guards']['gpu_cutoff_mib'] and r['max_gpu_temperature_c']<m['guards']['temperature_cutoff_c'],'actual sampled resource gates')
 return qualified

def summarize(a,b,m):
 req(a['tag']=='q8' and b['tag']=='q4','ordered arm');obs={x['tag']:replay_arm(x,m) for x in (a,b)};k=keys();plan=d.p.load_rows()[2];out={};maps={}
 for tag in ('q8','q4'):
  labels={};g=Counter(planned=12);pairs={};table=[];arm=a if tag=='q8' else b
  g['attempted']=len(arm['report']['attempted']);g['qualified']=len(obs[tag]);g['technical_unqualified']=g['attempted']-g['qualified'];g['unattempted']=12-g['attempted']
  for row in plan:
   i=row['dispatch_id'];key=k[i];o=b45.outcome(obs[tag].get(i),key);label=row['label'];_,seed,state,query=label.rsplit(':',3);rec=dict(dispatch_id=i,state=state,seed=int(seed),query=query,**o);table.append(rec);labels[i]=rec;g['strict']+=o['required_match'] is True;g['identification_correct']+=o['identification_match'] is True;g['numeric']+=o['kind']=='numeric';g['abstain']+=o['kind']=='abstain';g['unresolved']+=o['required_match'] is None
   if key['exact'] is None:g['unidentified_numeric']+=o['kind']=='numeric';g['unidentified_abstain']+=o['kind']=='abstain'
   else:g['identified_numeric']+=o['kind']=='numeric';g['identified_abstain']+=o['kind']=='abstain';g['identified_strict']+=o['required_match'] is True
   pairs.setdefault((int(seed),state),{})[query]=rec
  pr=[]
  for (seed,state),r in sorted(pairs.items()):
   x,y=r['H'],r['not H'];num=x['kind']==y['kind']=='numeric';s=F(x['value'])+F(y['value']) if num else None
   pr.append(dict(seed=seed,state=state,numeric_sum=str(s) if num else None,complement_coherent=s==1 if num else True if x['kind']==y['kind']=='abstain' else False if x['kind'] and y['kind'] else None,strict_pair=(x['required_match'] and y['required_match']) if x['required_match'] is not None and y['required_match'] is not None else None))
  g['both_numeric_pairs']=sum(x['numeric_sum'] is not None for x in pr);g['coherent_numeric_pairs']=sum(x['numeric_sum']=='1' for x in pr);g['strict_pairs']=sum(x['strict_pair'] is True for x in pr)
  ae=[F(x['abs_exact']) for x in table if x['abs_exact'] is not None];ag=[F(x['abs_grid']) for x in table if x['abs_grid'] is not None]
  out[tag]=dict(counts=dict(g),numeric_identified_error_denominator=len(ae),mean_abs_exact=str(sum(ae,F(0))/len(ae)) if ae else None,mean_abs_grid=str(sum(ag,F(0))/len(ag)) if ag else None,rows=table,pairs=pr);maps[tag]=labels
 joined=[]
 for row in plan:
  i=row['dispatch_id'];x=maps['q8'][i];y=maps['q4'][i];both=i in obs['q8'] and i in obs['q4'];joined.append(dict(dispatch_id=i,both_qualified=both,raw_equal=obs['q8'][i]['text']==obs['q4'][i]['text'] if both else None,mode_equal=x['kind']==y['kind'] if both else None,strict_q8=x['required_match'],strict_q4=y['required_match']))
 return dict(arms=out,paired=joined,both_qualified=sum(x['both_qualified'] for x in joined),raw_equal=sum(x['raw_equal'] is True for x in joined),mode_equal=sum(x['mode_equal'] is True for x in joined),scientific_acceptance=False,independence_claimed=False,imputed=False)
def build():
 m=d.validate(PIN);a,b=(arm(t) for t in d.ARM_ORDER);return dict(schema='v36_b66_cuda_generation_receipt_v1',manifest_sha256=PIN,arms=[a,b],summary=summarize(a,b,m))
def replay(r):
 m=d.validate(PIN);req(r['manifest_sha256']==PIN and r['summary']==summarize(*r['arms'],m),'receipt replay');return r
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--collect',action='store_true');x=a.parse_args()
 if x.collect:
  r=build();replay(r);raw=p.canonical(r);OUT.open('xb').write(raw);print(p.sha(raw));print(p.canonical(r['summary']).decode())
 else:print(p.canonical(replay(load_json(OUT))['summary']).decode())