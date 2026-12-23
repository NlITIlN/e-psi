"""Source-linked prospective requirement index, without assigning historical T IDs."""
from pathlib import Path
import subprocess
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SPEC='docs/E_Psi_Spec_v3_5_RU_repaired.md'
PIN='40bf1e978a809cad2d5be49844beb4177e4a9f2b1ad121af3eef8608df86b188'
SNAP='6504d237847356863b063425058693b2a4b350f8'
ARTIFACTS={
    "test_metric_denominators.py": "fd7ed92ad9bc2cdb026d6bbd0bf242796a4e3b24c63921f337f804cbf964be69",
    "test_t05_rules_reference.py": "24df76ef68035bed0309ea7aecc18168c7fbf3916b13f653c2340c5d74cf8955",
    "test_t15_t16_reference.py": "e4f806fd884ee63e53605bf0993c47c67b074300f44c26eab3872f0f5e0e912a",
    "test_a_pilot_reference.py": "a60575c97ca0d84cb2831ebff95d47b6482e2d6c92e747a6b0460f20cc50788a",
    "step3_r05_r06_suite.py": "522d72f9044718565faf2bd0e2400caa8a519156a52d661601034d94f4e137ad",
    "historical_traceability_dev13.py": "3e733ae58a496f483573f5f85c138f297bb8792d30f7206d7bbb86478d1535d5",
    "b_rounding_attainment_dev03.py": "46706faa0b997d35b1fde6f5edc289ba31d948cb89e02495b143ae015669588b",
    "c_budget_sensitivity_dev15.py": "d577558b8b08c957cb5faef1e482100c57af602b9f35b601e5c02c573e412e4d",
    "options_joint_dev18.py": "95e56adbe20d15474eee1b265c5081a03f1beda2d44dbc4f798a3e42206c66a5",
    "friction_dev19.py": "3e9b994a9cc24c94ae0dc536a1f1517e6fbbdde39fbf18877cb22009ad6116a3",
    "trajectory_dev21.py": "b4dcc72cab4f94334d8477d4be3b596be160a208b26b6430f27d189718f35ffb",
    "r13_calibration_contract.py": "e529240f6015dee59e22d682dc1923d2ea78200f03846addf143d6899aa8a77a",
    "cumulative_seen_dev17.py": "157d33819b2b9399896d1f3198945f0c0936904d5643954d0157eadb8928a0c1",
    "a013_local_plan.py": "853118b3c8a67fea1ff64678d32f68f6058dd38275433b44b7c5f00642496617",
    "a013_local_receipt.py": "758a2752f86c47b0c7e178f62062c9c3f01197640cdbe75f3f4112473108fb65"
}
PATH=BASE/'evidence/v36_phase0_trace_dev25_2026-12-23.json'
ROWS=[
('P0-R01-SCOPE',17,51,['test_a_pilot_reference.py'],'finite identification and task scope only'),
('P0-R02-DATA',53,60,['test_t15_t16_reference.py','cumulative_seen_dev17.py'],'reference integrity, not complete production permissions'),
('P0-R03-MASS',63,70,['test_metric_denominators.py'],'weighted synthetic evidence, free graph missing'),
('P0-R04-OBLIGATION',72,77,['test_t05_rules_reference.py'],'rule reference; proposed F0 separately; no actual obligation gold'),
('P0-R05-UPDATE',79,95,['step3_r05_r06_suite.py','b_rounding_attainment_dev03.py'],'theory and rounding; live controls fail in some fixtures'),
('P0-R06-FACTOR',97,112,['step3_r05_r06_suite.py'],'theoretical rank not empirical repeat independence'),
('P0-R07-TASK-A',114,117,['test_a_pilot_reference.py','a013_local_plan.py','a013_local_receipt.py'],'author and machine pilot labels, no human gold'),
('P0-R08-C',119,127,['c_budget_sensitivity_dev15.py'],'conditional missingness, not causal inference'),
('P0-R09-STATIC',129,140,['test_metric_denominators.py'],'exact projection diagnostics, prospective freeze needed'),
('P0-R10-FRICTION',142,144,['options_joint_dev18.py','friction_dev19.py'],'prospective semantics, not adopted historical contract'),
('P0-R11-DYNAMICS-PANEL',145,161,['trajectory_dev21.py'],'prospective trajectory; separate panel draft; no population simultaneous CI'),
('P0-R12-OUTPUT',163,169,[],'production episode card and aggregation evaluation unverified'),
('P0-R13-RELEASE',171,182,['r13_calibration_contract.py','cumulative_seen_dev17.py'],'technical gate only; Calibration/Holdout untouched'),
('P0-R14-REPLAY',184,201,['test_t15_t16_reference.py','historical_traceability_dev13.py'],'historical runner and 12 base IDs remain missing'),
]
def build():
    raw=(BASE/SPEC).read_bytes()
    if sha(raw)!=PIN:raise ValueError('spec source')
    lines=raw.decode('utf8').splitlines()
    for path,pin in ARTIFACTS.items():
        b=subprocess.check_output(['git','show',SNAP+':'+path],cwd=BASE)
        if sha(b)!=pin:raise ValueError('historical artifact digest: '+path)
    rows=[]
    for id,start,end,files,gap in ROWS:
        excerpt='\n'.join(lines[start-1:end]).encode('utf8')
        rows.append(dict(requirement_id=id,source_lines=[start,end],source_excerpt_sha256=sha(excerpt),
            artifacts={f:ARTIFACTS[f] for f in files},status='partial_technical_reference' if files else 'unverified',remaining=gap,historical_T_assignment=None))
    return dict(schema='methodology_prospective_source_trace_dev25_v1',spec_path=SPEC,spec_sha256=PIN,artifact_snapshot_commit=SNAP,rows=rows,
        source_identifier_count=len(rows),historical_unmapped_count=12,historical_runner_recovered=False,all_requirements_verified=False,scientific_acceptance=False,model_training=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),len(d['rows']))
