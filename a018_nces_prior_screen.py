"""A018 actual uncached prior composite, compared to isolated audit. No dispatch."""
import time,json
from a018_nces_source_candidate import BASE,PATH,candidate,verify
from a018_nces_local_plan import load
from seen_cache_dev55 import fingerprint
from seen_cache_isolated_dev57 import isolated
from c_blind_packet_containment_dev56 import screen
from b_runner_dev01 import canonical,sha
OUT=BASE/'evidence/v36_a018_nces_prior_screen.json'
if __name__=='__main__':
    verify();load();before=fingerprint();c=candidate();start=time.monotonic();z=screen(c);elapsed=time.monotonic()-start
    check=isolated([dict(name='a018',candidate=c)])
    if check['results'][0]['result']!=z or fingerprint()!=before:raise ValueError('audit mismatch or mutation')
    d=dict(**z,candidate_sha256=sha(PATH.read_bytes()),prior_uncached_seconds=elapsed,isolated_check=check,source_root=c['root'],scientific_acceptance=False,model_training=False)
    b=canonical(d);OUT.open('xb').write(b);print(sha(b),json.dumps(z),elapsed,flush=True)
