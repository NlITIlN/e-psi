"""Dev66: prospective precision-file contrast under a single matched CUDA condition."""
import argparse,os,secrets,socket,subprocess,threading,time
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError
import b_quantization_dev65_cuda_probe as p
from b_runner_dev01 import from_http
from run_b_reproduction_dev50_windows import think_view,flags_for
from b_quantization_dev65_cuda_receipt import PIN as AUX_PIN
COMPARISON=p.REPO/'evidence/v36_b65_cuda_comparison.json'
PINS={'q4':'a5fd4c7ebf05dd06e090f509bffd76553ebefd8c4a3beb4824d3c301b889e96f','q8':'f0ab870d21b37cc1619d73c63d5cf998cb3da9fb0d3d3d4f0f1f3d3a32a4600c'}
COMPARE_SHA='b401487c41785da80bd3f8685a43aa0a3c7e325d7ecd51c958bfc49d5588cdc9'
PATH=p.REPO/'evidence/v36_b_quantization_dev66_generation_manifest.json'
ROOT=p.ROOT/'b66_cuda_generation_v1'
ARM_ORDER=('q8','q4')
req=p.require

def aux(tag):
 f=p.REPO/('evidence/v36_b65_cuda_'+tag+'_probe.json');raw=f.read_bytes();req(p.sha(raw)==PINS[tag],'aux pin');d=p.strict_json(raw);req(d['tag']==tag and d['report']['observed']==12 and d['report']['error'] is None and d['report']['resource_guard'] is False,'aux qualification');return d

def build():
 m=p.validate(AUX_PIN);b=COMPARISON.read_bytes();req(p.sha(b)==COMPARE_SHA,'comparison pin');c=p.strict_json(b);req(c['eligible_for_separate_generation_preregistration'] is True and c['inference_dispatched'] is False,'aux eligible')
 a,z=[aux(t) for t in ('q4','q8')];req(a['report']['rows']==z['report']['rows'] and a['effective_props']==z['effective_props']==m['expected_props'],'exact aux match')
 rows=p.load_rows()[2];req([x['dispatch_id'] for x in rows]==[x['dispatch_id'] for x in a['report']['rows']],'roster');req(p.sha(p.canonical(rows))==m['roster_sha256'],'roster pin')
 req(all(x['payload']['cache_prompt'] is False and x['payload']['temperature']==.4 and x['payload']['max_tokens']==768 and x['payload']['seed'] in (42,1009) and x['payload']['stream'] is False for x in rows),'frozen payload')
 return dict(schema='v36_b66_cuda_generation_v1',aux_manifest= AUX_PIN,aux_receipts=PINS,aux_comparison=COMPARE_SHA,runner_sha256=p.digest(Path(__file__)),arm_order=list(ARM_ORDER),commands=m['commands'],model_hashes=m['model_hashes'],roster_sha256=m['roster_sha256'],planned_per_arm=12,dispatch_ids=[x['dispatch_id'] for x in rows],request_sha256=[p.sha(p.canonical(x['payload'])) for x in rows],guards={k:m[k] for k in ('host_preload_bytes','host_cutoff_bytes','gpu_preload_mib','gpu_cutoff_mib','temperature_preload_c','temperature_cutoff_c')},scope='two new matched CUDA arms, model artifact contrast only, one linked fictional family, no scientific admission or weight updates',comparison_metrics=['technical status and unresolved counts','key-specific exact and grid errors on identifiable valid numeric outputs','identification mode and strict answer','pair sum/coherence distinct from correctness','paired raw bytes per exact request'],scientific_acceptance=False,independence_claimed=False,model_training=False)

def validate(pin):
 b=PATH.read_bytes();req(p.sha(b)==pin,'generation manifest pin');m=p.strict_json(b);req(m==build(),'generation manifest replay');return m

def check_wire(row,body,expected_count,kind,module):
 q=p.strict_json(body);o=from_http({'case_id':row['dispatch_id'],'payload':row['payload']},body);c=q['choices'][0];msg=c['message'];req(o['status']=='ok','cache or transport stop');req(type(o['text']) is str and o['text'].strip(),'empty response')
 usage=q.get('usage',{});timings=q.get('timings',{});req(type(usage.get('prompt_tokens')) is int and usage['prompt_tokens']==expected_count and type(timings.get('prompt_n')) is int and timings['prompt_n']==expected_count,'actual token count mismatch')
 v=think_view(o['text'],msg.get('reasoning_content'));req(not flags_for({'status':'ok'},{'usage':usage,'view':v}) and module.canonical_body(v['answer_body'],kind),'technical format stop');return o

def run(tag,pin):
 m=validate(pin);req(tag in ARM_ORDER,'arm');out=ROOT/tag;req(not out.exists(),'already attempted')
 if tag=='q4':
  r=p.strict_json((ROOT/'q8'/'report.json').read_bytes());req(r['manifest_sha256']==pin and r['observed']==12 and r['error'] is None and not r['resource_guard'] and r['qualified']==12,'Q8 must complete first')
 d,disc=p.static(tag,AUX_PIN);g=p.gpu();h=p.available();req(p.gate(h,g),'resource gate no launch')
 with socket.socket() as s:s.bind(('127.0.0.1',17861))
 ROOT.mkdir(exist_ok=True);out.mkdir();key=secrets.token_urlsafe(32);env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))};env['LLAMA_API_KEY']=key
 module,kind,rows,_,_=p.load_rows();expected=aux(tag)['report']['rows'];p.dump(out/'metadata.json',dict(manifest_sha256=pin,tag=tag,model_sha256=m['model_hashes'][tag],command=m['commands'][tag],device_discovery=disc,host_preload_bytes=h,gpu_preload=g,planned=12,scientific_acceptance=False));p.dump(out/'plan.json',rows)
 def request(endpoint,payload=None,timeout=10):
  hdr={'Authorization':'Bearer '+key}
  if payload is not None:hdr['Content-Type']='application/json'
  ask=Request(p.BASE+endpoint,data=None if payload is None else p.canonical(payload),headers=hdr)
  with p.OPENER.open(ask,timeout=timeout) as res:return res.read()
 stop=threading.Event();low=threading.Event();samples=[];seen=[];attempted=[];err=None
 with (out/'server.log').open('xb') as log:
  proc=subprocess.Popen(p.command(tag),stdout=log,stderr=subprocess.STDOUT,cwd=p.BIN,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
  def watch():
   while not stop.wait(1):
    if proc.poll() is not None:break
    try:n=p.available();g=p.gpu();samples.append((n,g['free_mib'],g['temperature_c']));ok=p.safe(n,g)
    except Exception:ok=False
    if not ok:low.set();proc.terminate();break
  w=threading.Thread(target=watch,daemon=True);w.start()
  try:
   end=time.monotonic()+180
   while time.monotonic()<end:
    req(proc.poll() is None and not low.is_set(),'server stopped or resource guard')
    try:
     if p.strict_json(request('/health',timeout=2)).get('status')=='ok':break
    except (OSError,ValueError):time.sleep(1)
   else:raise TimeoutError('health timeout')
   props=p.strict_json(request('/props'));p.validate_actual_props(props,d);p.dump(out/'effective_props.json',p.props_projection(props))
   for row,e in zip(rows,expected,strict=True):
    req(proc.poll() is None and not low.is_set() and p.safe(p.available(),p.gpu()),'resource gate before request')
    i=row['dispatch_id'];render=p.strict_json(request('/apply-template',{'messages':row['payload']['messages'],'add_generation_prompt':True})).get('prompt');req(type(render) is str and render,'render missing');ts=p.strict_json(request('/tokenize',{'content':render,'add_special':True,'parse_special':True})).get('tokens');req(type(ts) is list and ts and all(type(t) is int for t in ts),'tokens missing')
    rr=dict(dispatch_id=i,render_sha256=p.sha(render.encode()),tokens_sha256=p.sha(p.canonical(ts)),token_count=len(ts));req(rr==e,'new rendered tokens differ');p.dump(out/(i+'-render.json'),rr)
    req(not low.is_set() and p.safe(p.available(),p.gpu()),'resource gate before completion');(out/(i+'-request.json')).open('xb').write(p.canonical(row['payload']));attempted.append(i)
    t=time.monotonic()
    try:body=request('/v1/chat/completions',row['payload'],180)
    except HTTPError as ex:(out/(i+'-http-error.bin')).open('xb').write(ex.read());raise
    (out/(i+'-http.json')).open('xb').write(body);o=check_wire(row,body,e['token_count'],kind,module);rec=dict(dispatch_id=i,parsed=o,raw_sha256=p.sha(body),seconds=time.monotonic()-t);seen.append(rec);p.dump(out/(i+'-result.json'),rec);print(tag,i,'qualified',flush=True)
  except Exception as ex:err=type(ex).__name__+': '+str(ex)
  finally:
   stop.set();w.join(timeout=15)
   if proc.poll() is None:proc.terminate()
   try:proc.wait(timeout=10)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
 r=dict(schema='v36_b66_cuda_generation_actual_v1',manifest_sha256=pin,tag=tag,planned=12,attempted=attempted,observed=len(seen),qualified=len(seen),rows=seen,error=err,not_attempted=[r['dispatch_id'] for r in rows[len(attempted):]],resource_guard=low.is_set(),min_host_bytes=min((x[0] for x in samples),default=None),min_gpu_mib=min((x[1] for x in samples),default=None),max_gpu_temperature_c=max((x[2] for x in samples),default=None),scientific_acceptance=False,independence_claimed=False,model_training=False)
 p.dump(out/'report.json',r);print(p.canonical(r).decode());return err is None and len(seen)==12 and not low.is_set()
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--write-plan',action='store_true');a.add_argument('--pin');a.add_argument('--arm',choices=ARM_ORDER);x=a.parse_args()
 if x.write_plan:
  b=p.canonical(build());PATH.open('xb').write(b);print(p.sha(b))
 elif x.arm and x.pin:raise SystemExit(0 if run(x.arm,x.pin) else 2)
 else:raise SystemExit('explicit action required')