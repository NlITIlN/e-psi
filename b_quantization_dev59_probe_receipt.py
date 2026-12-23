"""Replay checkpoint: capture and compare non-generative Q4/Q8 evidence."""
import argparse
from b_runner_dev01 import canonical,sha,strict_json
from b_quantization_dev59_probe import PATH,ROOT,REPO,MODELS,require,load_rows,validate_manifest
import b_report_identification_dev45_receipt as b45
PIN='d47a8c8e15abb06276cd9bb975cdf1c740908cd33ef4de6ebe2df77ee778cf0a'
def output(tag):return REPO/('evidence/v36_b_quantization_dev59_'+tag+'_probe.json')
def past():
    old=b45.read(b45.PATH);summary=b45.replay(old)
    base=next(x for x in summary['runs'] if x['metadata']['model']=='8b')
    return {r['dispatch_id']:strict_json(b45.unwire(r['raw_http'])) for r in base['rows']}
def verify(d):
    m=validate_manifest(PIN);tag=d['tag'];name,h,mem=MODELS[tag];report=d['report'];meta=d['metadata']
    require(d['manifest_sha256']==PIN==meta['manifest_sha256']==report['manifest_sha256'],'manifest pin')
    require(meta['tag']==tag==report['tag'] and meta['model_sha256']==h and meta['command']==m['commands'][tag],'arm')
    require(meta['preload_memory_bytes']>=mem*2**30 and meta['inference_dispatched'] is False,'preload')
    require(report['observed']==len(report['rows']) and report['planned']==12 and report['inference_dispatched'] is False,'count/scope')
    require(d['inference_dispatched'] is False and d['admitted'] is False and d['independence_claimed'] is False,'scope')
    rows=report['rows'];expected=load_rows()[2]
    require([x['dispatch_id'] for x in rows]==[x['dispatch_id'] for x in expected[:len(rows)]],'row order')
    for r in rows:
        require(type(r['token_count']) is int and r['token_count']>0 and
                all(type(r[k]) is str and len(r[k])==64 and all(c in '0123456789abcdef' for c in r[k]) for k in ('render_sha256','tokens_sha256')),'row data')
    old=past();matches=sum(r['token_count']==old[r['dispatch_id']]['usage']['prompt_tokens']==old[r['dispatch_id']]['timings']['prompt_n'] for r in rows)
    require(matches==d['historical_count_matches'],'historical count')
    ok=report['error'] is None and not report['memory_guard'] and len(rows)==12 and d['effective_props']==m['expected_props']
    require(ok==d['probe_pass'],'probe status')
    return ok
def collect(tag):
    root=ROOT/('b59_render_probe_'+tag+'_v1');r=strict_json((root/'report.json').read_bytes());meta=strict_json((root/'metadata.json').read_bytes())
    props=strict_json((root/'effective_props.json').read_bytes()) if (root/'effective_props.json').exists() else None
    for row in r['rows']:require(row==strict_json((root/(row['dispatch_id']+'.json')).read_bytes()),'row receipt mismatch')
    old=past();matches=sum(x['token_count']==old[x['dispatch_id']]['usage']['prompt_tokens']==old[x['dispatch_id']]['timings']['prompt_n'] for x in r['rows'])
    m=validate_manifest(PIN);ok=r['error'] is None and not r['memory_guard'] and len(r['rows'])==12 and props==m['expected_props']
    d=dict(schema='v36_b59_probe_receipt_v1',tag=tag,manifest_sha256=PIN,metadata=meta,report=r,effective_props=props,
           historical_count_matches=matches,probe_pass=ok,server_log_sha256=sha((root/'server.log').read_bytes()),
           report_raw_sha256=sha((root/'report.json').read_bytes()),inference_dispatched=False,admitted=False,independence_claimed=False)
    verify(d);return d
def compare(a,b):
    require(a['tag']=='q4' and b['tag']=='q8','ordered arms')
    ready=verify(a) and verify(b)
    equal=ready and a['report']['rows']==b['report']['rows'] and a['effective_props']==b['effective_props']
    return dict(both_probes_pass=ready,rendered_token_rows_equal=equal,eligible_for_separate_generation_preregistration=equal,
                inference_dispatched=False,scientific_acceptance=False,independence_claimed=False)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--collect',choices=MODELS);a.add_argument('--compare',action='store_true');x=a.parse_args()
    if x.collect:
        d=collect(x.collect);raw=canonical(d);output(x.collect).open('xb').write(raw);print(sha(raw),d['probe_pass'],d['historical_count_matches'])
    elif x.compare:print(canonical(compare(*(strict_json(output(t).read_bytes()) for t in ('q4','q8')))).decode())
    else:raise SystemExit('explicit action required')