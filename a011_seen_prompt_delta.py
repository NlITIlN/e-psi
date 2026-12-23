"""Append fixed A011 prompt fingerprints before dispatch."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a011_local_plan import load,path,ROOT
from eval_exclusion_reference import digest,evaluate
from seen_content_delta_dev11 import evaluate_latest_dev11,verify as parent_verify
BASE=Path(__file__).parent
PATH=BASE/"evidence/v36_seen_a011_prompt_delta_2026-12-23.json"
PARENT_PIN="342cc0a5c820ecf718ad8f7e1b10eea4a4683a7987852706cfc9c00a0a9cd6af"
PLAN_PIN="1878ae26c77afaa869eb0b035a14e9813a0b13d307c467965d336c2eacfcc822"
RUNNER_PIN="300840b0e7ca61016a898e1d8f909a30d1a8c1ae903aab016c5cc208f80ce97e"
def build():
    p,k,m=load();prior=parent_verify()
    if sha(path("plan").read_bytes())!=PLAN_PIN:raise ValueError("fixed plan digest")
    texts=sorted({digest(x["payload"]["messages"][0]["content"]) for x in p})
    if len(texts)!=6:raise ValueError("prompt fingerprints")
    return dict(schema="methodology_seen_a011_prompt_delta_v1",parent_delta_sha256=PARENT_PIN,
        plan_sha256=PLAN_PIN,runner_sha256=RUNNER_PIN,root=ROOT,normalized_prompt_sha256=texts,
        template="a011_local_generation_v1",known_roots=prior["known_roots"],known_components=prior["known_components"],
        scientific_acceptance=False,independence_claimed=False,model_training=False)
def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError("prompt delta mismatch")
    return d
def evaluate_latest_a011(c):
    prior=evaluate_latest_dev11(c);d=verify()
    block=dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=d["normalized_prompt_sha256"],templates=[d["template"]])
    hits=evaluate(c,{"blocks":[block]})["collisions"]
    direct=sorted(set(prior["direct_collisions"])|set(hits))
    return dict(excluded=bool(direct),direct_collisions=direct,linked_collisions=sorted(set(prior["linked_collisions"])-set(direct)),independence_verified=False,admitted=False)
if __name__=="__main__":
    d=build();PATH.open("xb").write(canonical(d));print(sha(PATH.read_bytes()),len(d["normalized_prompt_sha256"]))