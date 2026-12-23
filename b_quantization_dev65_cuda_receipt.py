"""Dev65 actual auxiliary receipts: no model completion calls."""
import argparse,base64
from pathlib import Path
import b_quantization_dev65_cuda_probe as p
from b_quantization_dev59_probe_receipt import past
PIN='78b79e7892b9960d9ad4ee80514dbaa79ce1ed224bdbfb9b562ab09bd6198685'
def output(tag):return p.REPO/('evidence/v36_b65_cuda_'+tag+'_probe.json')
def wire(b):return {'base64':base64.b64encode(b).decode(),'sha256':p.sha(b),'bytes':len(b)}
def unwire(w):
 b=base64.b64decode(w['base64'],validate=True);p.require(len(b)==w['bytes'] and p.sha(b)==w['sha256'],'raw bytes');return b
def verify(d,m=None):
 m=p.validate(PIN) if m is None else m;tag=d['tag'];r=d['report'];meta=d['metadata'];req=p.require
 req(d['manifest_sha256']==PIN==meta['manifest_sha256']==r['manifest_sha256'],'manifest pin')
 req(tag==meta['tag']==r['tag'] and meta['model_sha256']==m['model_hashes'][tag] and meta['command']==m['commands'][tag],'arm identity')
 req(p.gate(meta['host_preload_bytes'],meta['gpu_preload']),'preload guard')
 disc=meta['device_discovery'];raw=unwire(d['discovery_raw']);req(p.sha(raw)==disc['sha256'] and p.strict_json(raw)==disc['receipt'],'device byte binding')
 a=disc['receipt']['attempts'];req(disc['receipt']['verified'] is True and 1<=len(a)<=2 and a[-1]['returncode']==0 and 'CUDA0: '+p.GPU in a[-1]['stdout'],'positive discovery')
 req(all(x['returncode']==0 and not(x['stdout']+x['stderr']).strip() for x in a[:-1]),'bounded retry')
 req(p.strict_json(unwire(d['report_raw']))==r and p.strict_json(unwire(d['metadata_raw']))==meta,'raw report/metadata')
 req(p.strict_json(unwire(d['props_raw']))==d['effective_props'],'raw props')
 log=unwire(d['server_log']).decode('utf-8','replace');req('model loaded' in log and 'listening on http://127.0.0.1:17861' in log,'server ready')
 req(r['error'] is None and r['resource_guard'] is False and r['observed']==r['planned']==len(r['rows'])==12,'complete aux probe')
 req(r['min_host_bytes']>=m['host_cutoff_bytes'] and r['min_gpu_mib']>=m['gpu_cutoff_mib'] and r['max_gpu_temperature_c']<m['temperature_cutoff_c'],'sampled resource guards')
 for x in (d,r,meta,disc['receipt']):req(x['inference_dispatched'] is False,'no inference')
 req(d['scientific_acceptance'] is False and d['independence_claimed'] is False,'scope')
 req(d['effective_props']==m['expected_props'],'props match')
 rows=r['rows'];req([x['dispatch_id'] for x in rows]==[x['dispatch_id'] for x in p.load_rows()[2]],'ordered frozen roster')
 for x,rawrow in zip(rows,d['rows_raw'],strict=True):
  req(x==p.strict_json(unwire(rawrow)) and type(x['token_count']) is int and x['token_count']>0,'raw row')
  req(all(type(x[k]) is str and len(x[k])==64 and all(c in '0123456789abcdef' for c in x[k]) for k in ('render_sha256','tokens_sha256')),'row hashes')
 old=past();matches=sum(x['token_count']==old[x['dispatch_id']]['usage']['prompt_tokens']==old[x['dispatch_id']]['timings']['prompt_n'] for x in rows)
 req(matches==d['historical_count_matches'],'historical prompt count')
 return True
def collect(tag):
 root=p.ROOT/('b65_cuda_probe_'+tag+'_v1');raw={k:(root/f).read_bytes() for k,f in [('report','report.json'),('metadata','metadata.json'),('props','effective_props.json'),('server_log','server.log')]};r=p.strict_json(raw['report']);meta=p.strict_json(raw['metadata']);old=past();matches=sum(x['token_count']==old[x['dispatch_id']]['usage']['prompt_tokens']==old[x['dispatch_id']]['timings']['prompt_n'] for x in r['rows']);d=dict(schema='v36_b65_actual_cuda_aux_v1',tag=tag,manifest_sha256=PIN,report=r,metadata=meta,effective_props=p.strict_json(raw['props']),historical_count_matches=matches,report_raw=wire(raw['report']),metadata_raw=wire(raw['metadata']),props_raw=wire(raw['props']),server_log=wire(raw['server_log']),discovery_raw=wire((p.ROOT/meta['device_discovery']['file']).read_bytes()),rows_raw=[wire((root/(x['dispatch_id']+'.json')).read_bytes()) for x in r['rows']],inference_dispatched=False,scientific_acceptance=False,independence_claimed=False)
 verify(d);return d
def compare(a,b):
 m=p.validate(PIN);p.require(a['tag']=='q4' and b['tag']=='q8','ordered arms');verify(a,m);verify(b,m)
 equal=a['report']['rows']==b['report']['rows'] and a['effective_props']==b['effective_props'];return dict(schema='v36_b65_cuda_comparison_v1',both_probes_pass=True,ordered_render_token_hashes_equal=equal,eligible_for_separate_generation_preregistration=equal,observed=24,inference_dispatched=False,scientific_acceptance=False,independence_claimed=False,offload_layers_requested=m['layers'],actual_offload_layer_count_logged=False)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--collect',action='store_true');a.add_argument('--compare',action='store_true');x=a.parse_args()
 if x.collect:
  for tag in ('q4','q8'):
   d=collect(tag);raw=p.canonical(d);output(tag).open('xb').write(raw);print(tag,p.sha(raw),d['historical_count_matches'])
 elif x.compare:
  d=compare(*(p.strict_json(output(t).read_bytes()) for t in ('q4','q8')));raw=p.canonical(d);f=p.REPO/'evidence/v36_b65_cuda_comparison.json';f.open('xb').write(raw);print(p.sha(raw),raw.decode())
 else:raise SystemExit('explicit action required')