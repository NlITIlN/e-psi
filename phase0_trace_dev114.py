"""Prospective Phase0 section crosswalk, deliberately not historical T-ID remapping."""
from pathlib import Path
from collections import Counter
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
SPEC='docs/E_Psi_Spec_v3_5_RU_repaired.md'
FORMAL='evidence/v36_dev93_consolidated_formal_ledger.json'
REGRESSION='evidence/v36_dev113_integrated_regression.json'
PARENT='5106751df333bbdcb62d3202b780cf68871bb918'
ROWS=[
  [
    "R01-SCOPE",
    [
      "1.1",
      "1.2"
    ],
    [
      "v36_dev93_formal_checkpoint.md",
      "v36_dev110_fixed_power_plan.md"
    ],
    "A/B/C separate; TV/identification mathematical properties; development-only scope.",
    "Actual target population, independence and human reference; no hidden-intent or D claim."
  ],
  [
    "R02-DATA",
    [
      "2.1"
    ],
    [
      "v36_dev52_full_chain_result.md",
      "v36_seen_cache_dev55.md",
      "v36_dev77_actual_dev78_eia_reference.md",
      "v36_dev104_source_eligibility_manifest.md",
      "v36_dev105_source_screen_reference.md"
    ],
    "Pinned packet/hash/roster and known historical exclusion; manifest 26 seen records, no actual admitted family.",
    "Production schema/access, independently verified complete lineage and rights review; absence of exact match not independence."
  ],
  [
    "R03-MASS",
    [
      "3.1"
    ],
    [
      "v36_a_rounded_count_dev62.md",
      "v36_dev96_source_denominator.md",
      "v36_dev104_source_eligibility_manifest.md"
    ],
    "Exact mass partition and weighted denominator, rounding/identification separation, observed vs planned.",
    "Actual adjudicated obligation identities, criticality and weighting, complete semantic evidence."
  ],
  [
    "R04-OBLIGATION",
    [
      "3.2"
    ],
    [
      "v36_formal_f1_ledger_2026-12-23.md",
      "v36_dev98_friction_protocol_candidate.md"
    ],
    "C_rules/reference Boolean checks; nonnegative support and status/eligibility separate.",
    "Actual triggering, applicability and longitudinal status; independently adjudicated semantic obligations."
  ],
  [
    "R05-UPDATE",
    [
      "4.1",
      "4.2"
    ],
    [
      "v36_dev66_cuda_quantization_actual.md",
      "v36_dev71_peer_and_dev72_arithmetic_2026-12-23.md",
      "v36_dev75_14b_minimum_gate_actual.md",
      "v36_dev76_rational_stage_actual.md",
      "v36_dev79_certified_log_bounds.md",
      "v36_dev82_real_log_lean.md"
    ],
    "Exact posterior/rounding, certified log bounds, actual Q4/Q8 and 14B synthetic solver diagnostics; arithmetic failures are observed, not evaluator proof failures.",
    "No model-under-test passes Dev75 gate; no general size/weight causal conclusion; production score applicability and independent cases remain."
  ],
  [
    "R06-FACTOR",
    [
      "4.3"
    ],
    [
      "v36_formal_f6_ledger_2026-12-23.md",
      "v36_dev84_formal_f10_contrast.md",
      "v36_dev86_formal_f11_scale.md",
      "v36_dev87_formal_f12_range.md"
    ],
    "PSD covariance conditions, logit contrasts, exact finite/pairwise range and joint support.",
    "Actual covariance/seed/repeat design and independent root/paired data; PSD not independence; no latent mechanism claim."
  ],
  [
    "R07-TASK-A",
    [
      "5.1"
    ],
    [
      "v36_a_rounded_count_dev62.md",
      "v36_dev77_actual_dev78_eia_reference.md",
      "v36_dev97_nara_actual_result.md",
      "v36_dev111_macro_ba_reference.md",
      "v36_dev112_team_review_receipt.md"
    ],
    "Class-vs-triage distinction, exact source counterexamples; classwise CP brackets for equal-weight macro BA, unresolved completion.",
    "Actual predeclared class roster, semantic witness/predicate rules, lawful independent families and blinded human reference; macro design not adopted."
  ],
  [
    "R08-C",
    [
      "5.2"
    ],
    [
      "v36_c_blind_packet_seen_dev52.md",
      "v36_dev110_fixed_power_plan.md",
      "v36_dev112_team_review_receipt.md"
    ],
    "Finite DiD / joint support, synthetic blind packet; prospective IUT FPR/TPR power and eligibility caveats.",
    "Independent human reference, real population/conditions, actual C design and causal identification; no scientific release."
  ],
  [
    "R09-STATIC",
    [
      "6.1",
      "6.2"
    ],
    [
      "v36_formal_f4_ledger_2026-12-23.md",
      "v36_dev88_consolidated_formal_ledger.md"
    ],
    "TV, fixed weight, OLS/radius properties; 24 ledger OLS/radius rows reference-only, historical wiring unavailable.",
    "Freeze axes, orientation, degeneracy and aggregation; validate production wiring and real measurements."
  ],
  [
    "R10-FRICTION",
    [
      "6.3"
    ],
    [
      "v36_dev98_friction_protocol_candidate.md",
      "v36_dev99_joint_friction_candidate.md",
      "v36_dev100_schedule_candidate.md"
    ],
    "Occurrence-based cutoff/first-slot, useful-rank and joint support, fixed vs sequential vs adaptive; prospective semantics.",
    "Owner must choose content-useful vs target-only and primary schedule/cutoff; actual independent usefulness/refusal justification semantics."
  ],
  [
    "R11-DYNAMICS-PANEL",
    [
      "6.4",
      "6.5"
    ],
    [
      "v36_formal_f3_ledger_2026-12-23.md",
      "v36_dev90_formal_f14_beta.md",
      "v36_dev91_formal_f15_nominal.md"
    ],
    "Signed net/path, attrition and panel/interval boundaries; exact nominal agreements/undefined and beta model properties where tagged.",
    "Longitudinal identity, real panel design, simultaneous interval validity and fixed orientation/trajectory; no actual panel."
  ],
  [
    "R12-OUTPUT",
    [
      "7"
    ],
    [
      "v36_episode_card_dev51_lineage.md",
      "v36_dev52_full_chain_result.md",
      "v36_dev99_joint_friction_candidate.md"
    ],
    "Technical packet/field trace, exact report projections and unresolved values; not production output approval.",
    "Production card semantics and reporting, independent reference/citations; no fitted production decision interface."
  ],
  [
    "R13-RELEASE",
    [
      "8.1",
      "8.2",
      "8.3"
    ],
    [
      "v36_dev89_formal_f13_cp.md",
      "v36_dev90_formal_f14_beta.md",
      "v36_dev92_formal_f16_calibration.md",
      "v36_dev95_statistical_applicability.md",
      "v36_dev106_finite_frame_reference.md",
      "v36_dev107_stratified_frame_reference.md",
      "v36_dev109_expected_risk_reference.md",
      "v36_dev110_fixed_power_plan.md",
      "v36_dev112_team_review_receipt.md"
    ],
    "CP/nominal agreement/beta/rank exact properties; target-dependent IID, finite realized, stratified and expected-risk distinctions; power design.",
    "Actual prespecified target/sampling protocol; exchangeability/independence and rights/human proof, no Calibration/Holdout, all prospective."
  ],
  [
    "R14-REPLAY",
    [
      "9.1",
      "9.2"
    ],
    [
      "v36_historical_traceability_dev13.md",
      "v36_phase0_successor_matrix_dev51_addendum.md",
      "v36_dev93_formal_checkpoint.md",
      "v36_dev113_integrated_regression.md"
    ],
    "410 kernel-checked assertions, actual 1071 pass + historical skip, independent receipt replay; explicit formal/finite bridge statuses.",
    "12 unmapped original base test IDs, historical full runner not recovered; successor technical contract needs explicit adoption and independent trace review."
  ]
]
SOURCE_SECTIONS=('1.1-1.2','2','3.1','3.2','4.1-4.2','4.3','5.1','5.2','6.1-6.2','6.3','6.4-6.5','7','8.1-8.3','9.1-9.2')
IDS_UNMAPPED=('T01','T06','T07','T08','T09','T10','T11','T12','T13','T14','T17','T18')
def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def tags(section):
    return {re.match(r'^\d+(?:\.\d+)?',t.strip()).group() for t in section.split('/')}
def validate_and_report():
    assert sha(SPEC)=='40bf1e978a809cad2d5be49844beb4177e4a9f2b1ad121af3eef8608df86b188'
    assert sha(FORMAL)=='7e5cdba1a4d84011e003acf73e720fe60d64018df0247580cc224ef450bb4181'
    assert sha(REGRESSION)=='338470047f123bdb1b9826b71fd49dc47fc3b0601fe9c871ad2727f3c665fdda'
    historical='evidence/v36_historical_traceability_dev13_2026-12-23.json'
    assert sha(historical)=='2cbdc6e9a865568475d101b1be9b12b0bd1c9fefb6df309620b766aca0d3beb2'
    hist=json.loads((ROOT/historical).read_bytes())
    assert tuple(hist['unmapped_base_ids'])==IDS_UNMAPPED and not hist['historical_T01_T22_recovered']
    formal=json.loads((ROOT/FORMAL).read_bytes()); regression=json.loads((ROOT/REGRESSION).read_bytes())
    proofs=formal['rows']
    assert len(proofs)==len({r['theorem'] for r in proofs})==formal['total']==410
    files={}
    for q in proofs:
        assert q['proof_status']=='kernel_checked'
        if q['lean_file'] not in files: files[q['lean_file']]=sha(q['lean_file'])
        assert q['lean_sha256']==files[q['lean_file']],q['lean_file']
    byrows=[]
    for (rid,labels,docs,scope,gap),section in zip(ROWS,SOURCE_SECTIONS,strict=True):
        matched=[p for p in proofs if tags(p['section'])&set(labels)]
        byrows.append(dict(requirement='P0-'+rid,source_section=section,ledger_section_tags=labels,formal_theorems=[p['theorem'] for p in matched],formal_memberships=len(matched),formal_bridge_counts=dict(Counter(p['bridge_status'] for p in matched)),technical_evidence=[dict(path='docs/'+p,sha256=sha('docs/'+p)) for p in docs],technical_boundary=scope,remaining=gap,adopted=False,scientific_pass=False))
    seen={t for r in byrows for t in r['formal_theorems']}
    assert seen=={p['theorem'] for p in proofs}
    assert (regression['tests'],regression['passed'],regression['skipped'],regression['failed'],regression['errors'],regression['exit_code'])==(1072,1071,1,0,0,0)
    return dict(schema='v36_dev114_prospective_trace_v1',parent=PARENT,scope='method-development/evaluation partition only; source-section crosswalk, not new proof, production validation, historical T ID remapping or science adoption',source=dict(path=SPEC,sha256=sha(SPEC)),formal=dict(path=FORMAL,sha256=sha(FORMAL),unique_theorems=len(seen),crosswalk_memberships=sum(r['formal_memberships'] for r in byrows),source_file_count=len(files),source_files=files,bridge_counts=dict(Counter(p['bridge_status'] for p in proofs)),note='Section tag crosswalk is a locator, not evidence that every theorem proves the whole source requirement; tags overlap.'),regression=dict(path=REGRESSION,sha256=sha(REGRESSION),tested_head=regression['head'],tests=1072,passed=1071,skipped=1,errors=0,exit_code=0),historical_evidence=dict(path=historical,sha256=sha(historical)),historical_unmapped_ids=list(IDS_UNMAPPED),historical_runner_complete=False,successor_adopted=False,independent_trace_review_complete=False,scientific_admission=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False,rows=byrows)
if __name__=='__main__':
    print(json.dumps(validate_and_report(),sort_keys=True,indent=2))
