"""Dev59: non-generative actual preflight for a new matched Q4/Q8 design."""
import argparse,os,secrets,socket,subprocess,threading,time
from urllib.request import Request
from b_runner_dev01 import canonical,sha,strict_json
from b_quantization_dev58_plan import load_rows,normalized,require,Q4,Q8,Q8_BYTES,Q8_FILENAME
from b_quantization_dev58_gguf_header import header,Reader
from run_b_quantization_dev58_windows import available
from run_b_reproduction_dev50_windows import ROOT,REPO,SERVER,OPENER,BASE,digest,dump
PATH=REPO/'evidence/v36_b_quantization_dev59_probe_manifest.json'
BLOCK=REPO/'evidence/v36_b_quantization_dev58_preflight_block.json'
BLOCK_SHA='b36cf4e8cd7144f867cf8445c8bcabf084c84933e03d2c48359a59a579c1079d'
PARENT=REPO/'evidence/v36_b_quantization_dev58_manifest.json'
PARENT_SHA='eeacd6385699f66bc7d2c969c99df3d8453e097b2ae3d31c79b1aa0f2f0ffbc6'
OLD_PROPS=ROOT/'probe-b45identification-8b-cac3212c2d3403765adb4d505fd225c3/server_props.json'
OLD_PROPS_SHA='94292b1d7deac404fc18d4d13830bc46a85ff6f2e6087efdb4445f193d1ce6bf'
TEMPLATE_SHA='87a2728cb8dc9fe424d624542f6060ec05a1d285ebbec578bb078900e33396b5'
TEMPLATE=ROOT/'b59_q4_original_template.jinja'
MODELS={'q4':('Qwen3-8B-Q4_K_M.gguf',Q4,6.5),'q8':(Q8_FILENAME,Q8,10.5)}
COMMON=['--temp','0.8','--top-k','40','--top-p','0.95','--min-p','0.05','--typical-p','1.0',
        '--repeat-last-n','64','--repeat-penalty','1.0','--presence-penalty','0','--frequency-penalty','0',
        '--dry-multiplier','0','--dry-base','1.75','--dry-allowed-length','2','--dry-penalty-last-n','64',
        '--mirostat','0','--mirostat-lr','0.1','--mirostat-ent','5','--dynatemp-range','0','--dynatemp-exp','1',
        '--top-n-sigma','-1','--xtc-probability','0','--xtc-threshold','0.1','--adaptive-target','-1','--adaptive-decay','0.9']
PARAMS=('seed','temperature','dynatemp_range','dynatemp_exponent','top_k','top_p','min_p','top_n_sigma',
        'xtc_probability','xtc_threshold','typical_p','repeat_last_n','repeat_penalty','presence_penalty',
        'frequency_penalty','dry_multiplier','dry_base','dry_allowed_length','dry_penalty_last_n','mirostat',
        'mirostat_tau','mirostat_eta','adaptive_target','adaptive_decay','ignore_eos','chat_format',
        'reasoning_format','reasoning_in_content','samplers','speculative.types','backend_sampling','lora')
def embedded_template(p):
    with p.open('rb') as f:
        r=Reader(f);require(r.read(4)==b'GGUF' and r.n('I')==3,'GGUF v3');r.n('Q');nk=r.n('Q')
        require(0<nk<=10000,'bounded metadata')
        for _ in range(nk):
            k=r.string().decode();t=r.n('I');v=r.value(t)
            if k=='tokenizer.chat_template':
                require(t==8,'template type');return v
    raise ValueError('template missing')
def props_projection(props):
    p=props['default_generation_settings']['params']
    return dict(params={k:p[k] for k in PARAMS},n_ctx=props['default_generation_settings']['n_ctx'],
                template_sha256=sha(props['chat_template'].encode()),bos_token=props['bos_token'],eos_token=props['eos_token'],
                chat_template_caps=props['chat_template_caps'],model_alias=props['model_alias'])
def required_props():
    require(sha(OLD_PROPS.read_bytes())==OLD_PROPS_SHA,'historical Q4 props pin')
    p=props_projection(strict_json(OLD_PROPS.read_bytes()))
    require(p['template_sha256']==TEMPLATE_SHA and p['params']['top_k']==40,'historical actual props')
    return p
def command(tag):
    name,h,mem=MODELS[tag];args=load_rows()[3].copy();args[args.index('-m')+1]=str(ROOT/name)
    return args+['--jinja','--chat-template-file',str(TEMPLATE)]+COMMON
def build():
    require(sha(BLOCK.read_bytes())==BLOCK_SHA and sha(PARENT.read_bytes())==PARENT_SHA,'prior pin')
    old=strict_json(PARENT.read_bytes());m,kind,rows,args,q8=load_rows()
    require(sha(canonical(rows))==old['projected_roster_sha256'],'fixed request rows')
    require(all(r['payload']['temperature']==0.4 and type(r['payload']['messages'][0]['content']) is str and
                len(r['payload']['messages'])==1 and r['payload']['messages'][0]['role']=='user' for r in rows),'request scope')
    c4=normalized(command('q4'));c8=normalized(command('q8'))
    require(sum(a!=b for a,b in zip(c4,c8))==1,'one command factor')
    return dict(schema='v36_b59_equalized_preflight_v1',parent_sha256=PARENT_SHA,block_sha256=BLOCK_SHA,
                old_props_sha256=OLD_PROPS_SHA,template_sha256=TEMPLATE_SHA,expected_props=required_props(),
                roster_sha256=old['projected_roster_sha256'],planned_rows=12,model_hashes={'q4':Q4,'q8':Q8},
                commands={'q4':c4,'q8':c8},minimum_available_gib={'q4':6.5,'q8':10.5},cutoff_gib=1.5,
                scope='no inference; two local render/tokenization probes, new condition not original replay',
                scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate_manifest(pin):
    require(sha(PATH.read_bytes())==pin,'manifest SHA')
    saved=strict_json(PATH.read_bytes());require(saved==build(),'manifest replay')
    return saved
def static(tag,pin):
    d=validate_manifest(pin);name,h,mem=MODELS[tag];model=ROOT/name
    require(digest(model)==h,'weight digest')
    if tag=='q8':require(model.stat().st_size==Q8_BYTES,'Q8 size')
    parent=strict_json(PARENT.read_bytes());ver=subprocess.run([str(SERVER),'--version'],check=True,capture_output=True,text=True)
    require((ver.stdout+ver.stderr).strip()==parent['runtime'] and digest(SERVER)==parent['binary_sha256'] and
            {p.name:digest(p) for p in SERVER.parent.glob('*.dll')}==parent['runtime_dlls'],'runtime identity')
    a=header(ROOT/MODELS['q4'][0]);b=header(ROOT/MODELS['q8'][0]);keys={k for k in a['metadata'] if k.startswith(('tokenizer.','qwen3.')) or k=='general.architecture'}
    require(keys=={k for k in b['metadata'] if k.startswith(('tokenizer.','qwen3.')) or k=='general.architecture'},'shared metadata roster')
    require(all(a['metadata'][k]==b['metadata'][k] for k in keys-{'tokenizer.chat_template'}) and
            a['tensor_shapes']==b['tensor_shapes'] and a['tensor_types']!=b['tensor_types'],'non-template structure mismatch')
    template=embedded_template(ROOT/MODELS['q4'][0])
    require(sha(template)==TEMPLATE_SHA,'Q4 template source')
    if TEMPLATE.exists():require(TEMPLATE.read_bytes()==template,'existing template differs')
    else:TEMPLATE.open('xb').write(template)
    return d
def validate_actual_props(props,d):
    require(props_projection(props)==d['expected_props'],'actual defaults/template differ')
def probe(tag,pin):
    d=static(tag,pin);name,h,mem=MODELS[tag]
    require(available()>=mem*2**30,'insufficient available RAM; no server launch')
    out=ROOT/('b59_render_probe_'+tag+'_v1');require(not out.exists(),'already attempted; do not retry')
    with socket.socket() as sock:sock.bind(('127.0.0.1',17861))
    out.mkdir();key=secrets.token_urlsafe(32);env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','HF_TOKEN','LLAMA_API_KEY'))};env['LLAMA_API_KEY']=key
    dump(out/'metadata.json',dict(manifest_sha256=pin,tag=tag,model_sha256=h,command=d['commands'][tag],preload_memory_bytes=available(),inference_dispatched=False))
    def request(endpoint,payload=None,timeout=10):
        headers={'Authorization':'Bearer '+key}
        if payload is not None:headers['Content-Type']='application/json'
        req=Request(BASE+endpoint,data=None if payload is None else canonical(payload),headers=headers)
        with OPENER.open(req,timeout=timeout) as res:return strict_json(res.read())
    stop=threading.Event();low=threading.Event();mins=[];seen=[];err=None
    with (out/'server.log').open('xb') as log:
        proc=subprocess.Popen(command(tag),stdout=log,stderr=subprocess.STDOUT,cwd=SERVER.parent,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        def watch():
            while not stop.wait(1):
                if proc.poll() is not None:break
                n=available();mins.append(n)
                if n<1.5*2**30:low.set();proc.terminate();break
        w=threading.Thread(target=watch,daemon=True);w.start()
        try:
            until=time.monotonic()+180
            while time.monotonic()<until:
                require(proc.poll() is None and not low.is_set(),'server stopped or memory guard')
                try:
                    if request('/health',timeout=2).get('status')=='ok':break
                except (OSError,ValueError):time.sleep(1)
            else:raise TimeoutError('health timeout')
            props=request('/props');projection=props_projection(props);dump(out/'effective_props.json',projection)
            validate_actual_props(props,d)
            for row in load_rows()[2]:
                ask={'messages':row['payload']['messages'],'add_generation_prompt':True}
                rendered=request('/apply-template',ask);prompt=rendered.get('prompt')
                require(type(prompt) is str and prompt,'rendered prompt absent')
                tok=request('/tokenize',{'content':prompt,'add_special':True,'parse_special':True})
                ts=tok.get('tokens');require(type(ts) is list and ts and all(type(t) is int for t in ts),'token IDs unavailable')
                rec=dict(dispatch_id=row['dispatch_id'],render_sha256=sha(prompt.encode()),tokens_sha256=sha(canonical(ts)),token_count=len(ts))
                seen.append(rec);dump(out/(row['dispatch_id']+'.json'),rec)
        except Exception as ex:err=type(ex).__name__+': '+str(ex)
        finally:
            stop.set();w.join(timeout=3)
            if proc.poll() is None:proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    summary=dict(schema='v36_b59_live_preflight_v1',manifest_sha256=pin,tag=tag,rows=seen,planned=12,observed=len(seen),error=err,memory_guard=low.is_set(),min_available_bytes=min(mins) if mins else None,inference_dispatched=False)
    dump(out/'report.json',summary);print(canonical(summary).decode());return err is None and len(seen)==12
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--write-plan',action='store_true');a.add_argument('--pin');a.add_argument('--probe',choices=MODELS);x=a.parse_args()
    if x.write_plan:
        d=build();raw=canonical(d);PATH.open('xb').write(raw);print(sha(raw))
    elif x.probe and x.pin:raise SystemExit(0 if probe(x.probe,x.pin) else 2)
    else:raise SystemExit('explicit plan or non-generative probe required')