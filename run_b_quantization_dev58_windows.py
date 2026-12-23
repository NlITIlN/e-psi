"""Prospective bounded Q8-only replay; exact Q4 routing alias preserved, actual weights pinned."""
import argparse,ctypes,json,os,secrets,socket,subprocess,threading,time
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError
from run_b_reproduction_dev50_windows import ROOT,REPO,SERVER,OPENER,BASE,digest,dump,think_view,flags_for
from b_runner_dev01 import canonical,sha,strict_json
from b_quantization_dev58_plan import PATH,load_rows,normalized,require,Q4,Q8,Q8_BYTES,Q8_FILENAME
OUT=ROOT/'b58_quantization_q8_v1'
class Mem(ctypes.Structure):
    _fields_=[('len',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ('total','avail','total_page','avail_page','total_virtual','avail_virtual','extended')]
def available():
    m=Mem();m.len=ctypes.sizeof(Mem);require(bool(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))),'memory read');return m.avail

def preflight(manifest_sha,check_weights=True):
    require(len(manifest_sha)==64 and sha(PATH.read_bytes())==manifest_sha,'preregistered manifest pin');d=strict_json(PATH.read_bytes());m,kind,rows,args,q8=load_rows()
    require(d['q4_sha256']==Q4 and d['q8_sha256']==Q8 and d['q8_bytes']==Q8_BYTES and d['q4_command']==normalized(args) and d['q8_command']==normalized(q8) and d['grammar']==m.GRAMMAR and d['projected_roster_sha256']==sha(canonical(rows)),'frozen bindings')
    if check_weights:
        require((ROOT/Q8_FILENAME).stat().st_size==Q8_BYTES and digest(ROOT/Q8_FILENAME)==Q8,'Q8 weight identity')
        require(digest(ROOT/'Qwen3-8B-Q4_K_M.gguf')==Q4,'Q4 weight identity')
    v=subprocess.run([str(SERVER),'--version'],capture_output=True,text=True,check=True)
    require((v.stdout+v.stderr).strip()==d['runtime'] and digest(SERVER)==d['binary_sha256'] and {x.name:digest(x) for x in sorted(SERVER.parent.glob('*.dll'))}==d['runtime_dlls'],'runtime identity')
    from b_quantization_dev58_gguf_header import compare
    headers=compare(ROOT/'Qwen3-8B-Q4_K_M.gguf',ROOT/Q8_FILENAME)
    return d,m,kind,rows,q8,headers

def run(manifest_sha):
    d,m,kind,rows,args,headers=preflight(manifest_sha);require(available()>=10.5*2**30,'insufficient available RAM; no dispatch');require(not OUT.exists(),'prior dispatch exists; do not retry')
    with socket.socket() as sock:sock.bind(('127.0.0.1',17861))
    OUT.mkdir();key=secrets.token_urlsafe(32);env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))};env['LLAMA_API_KEY']=key
    alias=rows[0]['payload']['model'];dump(OUT/'plan.json',rows);dump(OUT/'metadata.json',dict(schema='b58_q8_dispatch',manifest_sha256=manifest_sha,actual_model_file=Q8_FILENAME,model_sha256=Q8,historical_routing_alias=alias,command=normalized(args),runtime=d['runtime'],grammar=m.GRAMMAR,planned=12,preload_memory_bytes=available(),runner_sha256=digest(Path(__file__)),header_comparison=headers))
    def request(endpoint,payload=None,timeout=5):
        h={'Authorization':'Bearer '+key}
        if payload is not None:h['Content-Type']='application/json'
        req=Request(BASE+endpoint,data=None if payload is None else json.dumps(payload,ensure_ascii=True).encode('utf-8'),headers=h)
        with OPENER.open(req,timeout=timeout) as res:return res.read()
    seen=[];stopped=False;stop=threading.Event();low=threading.Event();mins=[]
    with (OUT/'server.log').open('xb') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not stop.wait(1):
                if proc.poll() is not None:break
                a=available();mins.append(a)
                if a<1.5*2**30:
                    low.set();proc.terminate();break
        w=threading.Thread(target=watch,daemon=True);w.start()
        try:
            cutoff=time.monotonic()+180
            while time.monotonic()<cutoff:
                if proc.poll() is not None or low.is_set():raise RuntimeError('server stopped or memory guard')
                try:
                    if json.loads(request('/health',timeout=2)).get('status')=='ok':break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('health timeout')
            models=json.loads(request('/v1/models'));require(any(x.get('id')==alias for x in models['data']),'alias');dump(OUT/'models.json',models)
            for row in rows:
                if low.is_set():stopped=True;break
                t=time.monotonic();i=row['dispatch_id'];status='error';raw=None;details={}
                try:
                    body=request('/v1/chat/completions',row['payload'],180);(OUT/(i+'-http.json')).write_bytes(body);res=json.loads(body);c=res['choices'][0];msg=c['message'];raw=msg.get('content')
                    details.update(finish_reason=c.get('finish_reason'),usage=res.get('usage'),timings=res.get('timings'))
                    if type(raw) is str:details['view']=think_view(raw,msg.get('reasoning_content'))
                    if c.get('finish_reason')=='length':status='truncated'
                    elif c.get('finish_reason')=='stop' and type(raw) is str and raw.strip():status='ok'
                except HTTPError as ex:details['http_status']=ex.code;(OUT/(i+'-http-error.bin')).write_bytes(ex.read())
                except Exception as ex:details['error']=repr(ex)
                rec=dict(label=row['label'],dispatch_id=i,status=status,raw_text=raw);details['seconds']=time.monotonic()-t;details['technical_flags']=flags_for(rec,details)
                if low.is_set():details['technical_flags'].append('memory_guard')
                if status=='ok':
                    if res.get('model')!=alias or type(res.get('timings',{}).get('cache_n')) is not int or res['timings']['cache_n']!=0:details['technical_flags'].append('raw_binding_or_cache')
                    if not m.canonical_body(details.get('view',{}).get('answer_body'),kind):details['technical_flags'].append('grammar_output_contract')
                rec['details']=details;seen.append(rec);dump(OUT/(i+'-result.json'),rec)
                if details['technical_flags']:stopped=True;break
        except (RuntimeError,TimeoutError,ValueError,OSError) as ex:
            stopped=True;dump(OUT/'fatal.json',dict(error=str(ex),low_memory=low.is_set()))
        finally:
            stop.set();w.join(timeout=3)
            if proc.poll() is None:proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    dump(OUT/'report.json',dict(planned=12,observed=len(seen),technical_stop=stopped,rows=seen,not_observed=[x['dispatch_id'] for x in rows[len(seen):]],memory_guard=low.is_set(),min_available_bytes=min(mins) if mins else None))
    print(len(seen),stopped,low.is_set(),flush=True)
    return not stopped
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--manifest-sha',required=True);a.add_argument('--self-test',action='store_true');a.add_argument('--start-approved',action='store_true');x=a.parse_args()
    if x.self_test:preflight(x.manifest_sha);print('preflight weights and runtime OK; no inference')
    elif x.start_approved:raise SystemExit(0 if run(x.manifest_sha) else 2)
    else:raise SystemExit('explicit start required')
