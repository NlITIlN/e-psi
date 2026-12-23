"""Read-only local reproducibility check. No network calls, installs or model inference."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
from method_development_lock_dev07 import verify as lock_verify
from seen_content_delta_dev07 import verify as delta_verify
from b_new_structure_replay_dev07 import replay
from b_partial_control_replay_dev08 import build as partial_build
from b_review_math_dev09 import build as review_build
from a010_annotation_receipt import verify as annotation_verify

BASE=Path(__file__).resolve().parent
BASELINE="218f6808a8dcf40fca2fe5a4bd2120180c27ed82"
PINS={
 "evidence/v36_method_development_lock_dev07_2026-12-23.json":"417109e4b65b13d421594050d452de01437f55848b5683404005269ff4ef0845",
 "evidence/v36_seen_content_delta_dev07_2026-12-23.json":"e243f8caf97eaacfaf2772097bf90dddc6a5b465cc94a8b7129b08dd8561539f",
 "evidence/v36_b_new_structure_dev07_receipt_2026-12-23.json":"1deb5c0edc804e004b74e339375b6f2d00e09f6290503fda872eb704d9f8a87b",
 "evidence/v36_b_partial_control_dev08_2026-12-23.json":"d735eb124b094f136e24972571397716bad39275f252acc2648e354ed1a91c07",
 "evidence/v36_b_review_math_dev09_2026-12-23.json":"e203258753a5766b624d169a228fdd58d0171585963f1d1cd252f6e460097927",
 "evidence/v36_msi_phase0_pip_freeze_2026-12-23.txt":"eac5b73748e03112c3f251aaa968d615ffe2dd5d416a9febc07659c385dccba1",
 "requirements.txt":"7bd6b8946940b79948c548c8048e545684b91c8edc9444d8dfc0c8f76a97c0a7",
 "requirements-validation.txt":"848bfbdDB15e90bdcae0f82732e4fb04b1f147c0854c00caeeab1ec23a3c8845".lower(),
}
# Artifacts with exact bytes are hashed both in the pinned historical Git tree
# and in the working files as separately recorded by the original receipts.
def run(argv):
    env=dict(os.environ,PIP_NO_INDEX="1",PIP_DISABLE_PIP_VERSION_CHECK="1",
        PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",GIT_NO_LAZY_FETCH="1",
        GIT_OPTIONAL_LOCKS="0")
    cp=subprocess.run(argv,cwd=BASE,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
    return cp.stdout.decode("utf-8").replace("\r\n","\n").strip()

def git(*args):return run(["git",*args])
def py(*args):return run([sys.executable,*args])

def pin_bytes():
    actual={p:hashlib.sha256((BASE/p).read_bytes()).hexdigest() for p in PINS}
    if actual!=PINS:raise ValueError("pinned working input mismatch: "+str([p for p in PINS if actual[p]!=PINS[p]]))
    return actual

def installed_versions():
    frozen=py("-m","pip","freeze").splitlines()
    expected=(BASE/"evidence/v36_msi_phase0_pip_freeze_2026-12-23.txt").read_text(encoding="utf-8").splitlines()
    if sorted(frozen,key=str.casefold)!=sorted(expected,key=str.casefold):
        raise ValueError("installed dependency set differs from pinned MSI freeze")
    check=py("-m","pip","check")
    if check!="No broken requirements found.":raise ValueError("dependency check: "+check)
    return dict(pinned_distributions=len(expected),pip_check=check,python=sys.version.split()[0])

def main():
    before=git("status","--porcelain","--untracked-files=normal")
    if before:raise ValueError("verification requires clean checkout: "+before)
    head=git("rev-parse","HEAD")
    git("merge-base","--is-ancestor",BASELINE,head)
    if git("rev-parse","--is-shallow-repository")!="false":
        raise ValueError("complete local Git history required")
    before_pins=pin_bytes()
    env=installed_versions()
    lock=lock_verify();delta=delta_verify();b=replay();a=annotation_verify()
    partial=partial_build();review=review_build()
    for name,obj in (("v36_b_partial_control_dev08_2026-12-23.json",partial),
                     ("v36_b_review_math_dev09_2026-12-23.json",review)):
        if json.loads((BASE/"evidence"/name).read_bytes())!=obj:raise ValueError("rebuild mismatch "+name)
    if any((lock["scientific_acceptance"],delta["scientific_acceptance"],partial["scientific_acceptance"],review["scientific_acceptance"])):
        raise ValueError("scope widened")
    unit=py("-m","unittest","discover","-q")
    m=re.search(r"Ran (\d+) tests?",unit)
    if not m or int(m.group(1))<439 or not unit.endswith("OK"):raise ValueError("unit test result: "+unit)
    pytest=py("-m","pytest","-p","no:cacheprovider","-q","check_phase0_stack.py")
    if not re.search(r"\b4 passed\b",pytest):raise ValueError("specialized pytest result: "+pytest)
    sympy=py("check_t05_sympy.py");scipy=py("check_r13_scipy.py");sqlite=py("check_t16_sqlite.py")
    if "3249 finite CNF pairs" not in sympy or "CP comparisons 11660, near ties skipped 0; beta-binomial comparisons 393" not in scipy or "343 independent LEFT JOIN" not in sqlite:
        raise ValueError("independent suite result differs")
    if git("status","--porcelain","--untracked-files=normal")!=before or pin_bytes()!=before_pins or git("rev-parse","HEAD")!=head:
        raise ValueError("working tree or pinned evidence changed")
    return dict(schema="methodology_offline_verification_v1",code_head=head,baseline=BASELINE,
        scope="method-development/evaluation only",new_model_calls=0,model_training=False,scientific_acceptance=False,
        historical_T01_T22_recovered=False,environment=env,immutable_artifacts=lock["artifact_count"],
        known_roots=delta["known_roots"],known_components=delta["known_components"],
        b_dev07_observed=b["totals"]["observed"],a010_distinct_slots=a["aggregate_distinct_provider_slots"],
        b_dev08_pair_impossible=partial["counts"]["pair_impossible_under_any_common_reference"],
        b_dev09_symbolic_residuals=review["symbolic_residuals"],pins=before_pins,
        tests={"unittest":int(m.group(1)),"pytest":4,"hypothesis_examples_configured":150,
               "sympy_cnf":3249,"scipy_cp":11660,"scipy_beta_binomial":393,"sqlite_left_join":343},
        independent_output=[sympy,scipy,sqlite],clean_checkout_unchanged=True,
        network_commands_requested=False,network_isolation_claimed=False)
if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True,allow_nan=False))