"""Finite exact sensitivity enumeration; no probabilities over the grid assumed."""
from fractions import Fraction as F
from collections import Counter
import json
from b_joint_feasibility_dev05 import BASE,pair_prior,common,Interval
from b_rounding_attainment_dev03 import cell,odds
from b_runner_dev01 import strict_json,sha
from b_structured_oracle_dev04 import candidate_latent,candidate_union,STEP

def exhaustive():
    out={}
    for name,fixture in (("latent",candidate_latent()),("union",candidate_union())):
        p=F(fixture["T+"]["p0"]);lp=F(fixture["T+"]["lr"]);lm=F(fixture["T-"]["lr"])
        counts={k:Counter(pairs=0,g_compatible=0,g_compatible_but_T_wrong=0,both_marginal=0,joint=0,both_marginal_but_joint_false=0) for k in ("edge","other")}
        for i in range(1,20):
            for j in range(1,20):
                group="edge" if i in (1,19) or j in (1,19) else "other"
                r=pair_prior(F(i,20),F(j,20),p,lp,lm);c=counts[group]
                c["pairs"]+=1;c["g_compatible"]+=r["g_compatible"];c["g_compatible_but_T_wrong"]+=r["g_compatible"] and not r["pair_exact_joint"]
                c["both_marginal"]+=r["both_marginal"];c["joint"]+=r["pair_exact_joint"];c["both_marginal_but_joint_false"]+=r["both_marginal_but_joint_false"]
        out[name]={k:dict(v) for k,v in counts.items()}
    return out

def diagnostic_gates():
    p=BASE/"evidence/v36_b_structured_dev04_receipt_2026-12-23.json"
    d=strict_json(p.read_bytes())
    gates=[]
    for b in d["blocks"]:
        rs={r["arm"]:r for r in d["ledger"] if (r["model"],r["root"])==(b["model"],b["root"])}
        def gate(arms):
            matches=[rs[a]["oracle_match"] for a in arms]
            # Three-valued: false if observed contradiction; unknown if no contradiction but missing/invalid.
            return False if False in matches else None if None in matches else True
        gates.append(dict(model=b["model"],root=b["root"],control_prob=gate(("C1","C2","C3")),
            genuine_T_pair=gate(("T+","T-")),neutral_FW=gate(("F+","F-","W+","W-")),
            control_logit_gate_pass=b["control"]["control_logit_gate_pass"]))
    return sha(p.read_bytes()),gates

if __name__=="__main__":
    h,g=diagnostic_gates()
    d=dict(scope="mathematical enumeration only; not empirical error rates or independent samples",
        no_new_model_calls=True,model_training=False,scientific_acceptance=False,source_sha256=h,blocks=g,enumeration=exhaustive())
    print(d["enumeration"]);print(g)
    with (BASE/"evidence/v36_b_joint_grid_sensitivity_2026-12-23.json").open("x",encoding="utf8") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")

