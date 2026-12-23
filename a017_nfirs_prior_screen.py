"""Run once before A017 local dispatch; no inference or admission."""
from pathlib import Path
import time
from b_runner_dev01 import canonical,sha
from a017_nfirs_source_candidate import PATH as SOURCE,candidate,verify
from c_blind_packet_seen_dev52 import screen
BASE=Path(__file__).parent
OUT=BASE/'evidence/v36_a017_nfirs_prior_screen.json'
if __name__=='__main__':
    verify()
    if OUT.exists():raise ValueError('prior screen already recorded')
    t=time.monotonic();z=screen(candidate())
    if z['admitted'] or z['independence_verified']:raise ValueError('unexpected admission')
    d=dict(schema='v36_a017_prior_screen_v1',candidate_sha256=sha(SOURCE.read_bytes()),scope='exact reviewed prior screen only',seconds=time.monotonic()-t,**z)
    OUT.open('xb').write(canonical(d));print(sha(OUT.read_bytes()),d,flush=True)
