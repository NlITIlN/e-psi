"""Conservative historical T01-T22 traceability; no reconstruction of missing IDs."""
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import sha
from bc_candidate_reference import rounded
from step3_r05_r06_suite import run_self_tests
from test_metric_denominators import projection
from r13_calibration_contract import finite_threshold,marginal_rank
BASE=Path(__file__).parent
FILES=("docs/E_Psi_Spec_v3_5_RU_repaired.md","docs/legacy_v34_inventory.md","docs/studio_audit_recovery.md",
 "step3_r05_r06_suite.py","archive/studio_v34_audit/r13_power_simulator.py",
 "test_t05_rules_reference.py","test_t15_t16_reference.py","test_r13_calibration_contract.py")
def build():
    tests=run_self_tests()
    names=[r["test"] for r in tests]
    if set(names)!={"T02","T03","T04","T04_asym_LR","T19","T19_boundary","T21"} or not all(r["passed"] for r in tests):raise ValueError("Step 3")
    b=(F(4,5),F(1,5));p=((F(19,25),F(6,25)),(F(24,25),F(1,25)))
    raw,used,lower,R=projection(b,p,clip=False)
    D=[[p[i][j]-b[j]-raw*(F(i==j)-b[j]) for j in range(2)] for i in range(2)]
    if raw!=-F(1,5) or any(v for r in R for v in r) or any(v for r in D for v in r):raise ValueError("T10b")
    prior=F(3,5);o=prior/(1-prior)
    ps=[o*n/(1+o*n) for n in (F(4),F(1,4))]
    grid=[rounded(x,F(1,20)) for x in ps]
    if ps!=[F(6,7),F(3,11)] or grid!=[F(17,20),F(1,4)]:raise ValueError("T19 corrected")
    rank_k=marginal_rank(300,"0.05")
    if rank_k!=286 or finite_threshold([0]*286+["early"]*14,rank_k)!=(0,0) or finite_threshold([0]*285+["early"]*15,rank_k) is not None:raise ValueError("T20")
    adv=list(map(F,("2/100","2/100","80/100","85/100")));neu=[F(1,50)]*4
    def contrast(x):
        a,b,c,d=x;return (c+d-a-b)/2,d-b-c+a
    aa=contrast(adv);nn=contrast(neu);dr=[a-n for a,n in zip(aa,nn)]
    if dr!=[F(161,200),F(1,20)]:raise ValueError("T22")
    rec={k:dict(status="named_repaired_step3_self_test",evidence="step3_r05_r06_suite.py") for k in ("T02","T03","T04","T19","T21")}
    rec["T19"]["qualification"]="historical .30 negative arm is artificial fixture, corrected rounded Bayes .25; no rewriting"
    for k,file in (("T05","test_t05_rules_reference.py"),("T15","test_t15_t16_reference.py"),("T16","test_t15_t16_reference.py")):
        rec[k]=dict(status="independent_reference_only",evidence=file,qualification="scope covered, original historical executable not recovered")
    for k in ("T20","T22"):
        rec[k]=dict(status="archived_definition_independent_reference",evidence="docs/studio_audit_recovery.md; test_r13_calibration_contract.py",qualification="not proof of original runner or release")
    rows=[dict(id=f"T{i:02d}",**rec.get(f"T{i:02d}",dict(status="historical_id_unmapped",evidence=None))) for i in range(1,23)]
    return dict(schema="methodology_historical_traceability_dev13",source_file_sha256={f:sha((BASE/f).read_bytes()) for f in FILES},
        base_ids=rows,unmapped_base_ids=[x["id"] for x in rows if x["status"]=="historical_id_unmapped"],
        supplementary=["T04_asym_LR","T10b","T19_boundary"],actual_step3_self_test_ids=names,
        exact_t10b=dict(ols=str(raw),residuals=[[str(v) for v in r] for r in D],R=[[str(v) for v in r] for r in R]),
        exact_t19=dict(posterior=list(map(str,ps)),rounded=list(map(str,grid))),
        exact_t20=dict(rank=rank_k,max_early_finite=14,first_blocked=15),exact_t22=dict(main=str(dr[0]),did=str(dr[1])),
        historical_T01_T22_recovered=False,scientific_acceptance=False,model_training=False,new_model_calls=0)
if __name__=="__main__":
    import json
    d=build()
    with (BASE/"evidence/v36_historical_traceability_dev13_2026-12-23.json").open("x",encoding="utf-8",newline="\n") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print("step3",d["actual_step3_self_test_ids"],"unmapped",d["unmapped_base_ids"],"T10b",d["exact_t10b"],"T19",d["exact_t19"],"T20",d["exact_t20"],"T22",d["exact_t22"])