"""Read-only replay of B07 to a prospective completion-bound receipt."""
import json
from collections import defaultdict
from fractions import Fraction as F
from b_new_structure_replay_dev07 import replay,PIN,PATH
from b_partial_control_dev08 import completion_bounds
from b_runner_dev01 import BASE,sha

def build():
    rows=defaultdict(dict)
    for r in replay()["ledger"]:
        rows[r["model"],r["root"]][r["arm"]]=r
    out=[]
    for (model,root),r in sorted(rows.items()):
        observed={k:{"value":r[k]["value"],"reason":r[k]["reason"],"eligible":r[k]["logit_eligible"]} for k in ("C1","C2","C3")}
        # Crucially, a hypothetical unknown is never an alteration of raw observations.
        c={k:F(v["value"]) if v["eligible"] else None for k,v in observed.items()}
        result=completion_bounds(F(r["T+"]["value"]),F(r["T-"]["value"]),c,F(r["T+"]["lr"]),F(r["T-"]["lr"]))
        out.append(dict(model=model,root=root,observed_controls=observed,**result))
    return dict(schema="methodology_b_partial_control_dev08",source=PATH.name,source_sha256=PIN,
                model_training=False,scientific_acceptance=False,independence_claimed=False,new_model_calls=0,
                historical_observations_modified=False,blocks=out,
                counts=dict(blocks=len(out),actual_control_relative_calculable=sum(r["fixed_roster_actual_calculable"] for r in out),
                    pair_impossible_under_any_common_reference=sum(not r["unrestricted_shared_reference_possible"] for r in out),
                    hypothetical_valid_completion_impossible=sum(not r["hypothetical_valid_completion_possible"] for r in out)))
if __name__=="__main__":
    d=build()
    with (BASE/"evidence/v36_b_partial_control_dev08_2026-12-23.json").open("x",encoding="utf-8") as f:
        json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print(d["counts"])