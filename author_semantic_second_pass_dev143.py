"""Dev143 second author pass of source-derived draft: no independent semantic review."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
D=Path(__file__).resolve().parent
R=D if (D/'evidence').is_dir() else D.parent/'e-psi'
LOCAL=D/'evidence/v36_dev143_author_semantic_second_pass.json' if (D/'evidence').is_dir() else D/'v36_dev143_author_semantic_second_pass.json'
PINS={'evidence/v36_dev138_reference_challenges_draft.json':'2c46022373e23a7cd7d00bab7a7d5cce08cc72622198a47f3c1d084aceef16c6',
'evidence/v36_dev138_reference_draft.json':'481123f4b54f2711cb7d88da9c7cbe034cc5a55eccf5d561396176c4c68bbd1a',
'evidence/v36_dev130_fda_source_candidate.json':'718dad3d98245c165982ff6f34f8ec9128795bdf13956705f8b370008b93a434',
'evidence/v36_dev133_ftc_source_candidate.json':'ada66c3c33838b59ce24df30e768515e418651fcb19c5254d4b94c1046d7b38f'}
LPIN='8e949ff913ad8e45a1c075f93a63a3c30ac2aaf1c0f2713a716420f5410395d8'
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def read_pin(path,expected):
    b=path.read_bytes();req(sha(b)==expected,'pin mismatch '+path.name);return json.loads(b)
def witnesses():
    # NARA: common-denominator assumption illustrated, not inferred.
    numerator=F('4.8')
    ds=[numerator/F('0.9'),numerator/F('0.899')]
    req(ds[0]==F(16,3) and ds[1]!=ds[0] and all(round(100*numerator/d)==90 for d in ds),'rounded denominator witness')
    # USGS hypothetical possible round-to-nearest-thousand convention.
    req(round(239999,-3)==round(240001,-3)==240000,'rounded latent witness')
    # FDA: identical parent count and children, one disjoint and one overlapping configuration.
    parent=set(range(1,690))
    one=(set(range(1,93)),set(range(93,230)),set(range(230,315)))
    two=(set(range(1,93)),set(range(1,138)),set(range(1,86)))
    for ch in (one,two):
        req(tuple(map(len,ch))==(92,137,85) and all(x<=parent for x in ch),'nested count margins')
    req(len(set.union(*one))==314 and len(set.union(*two))==137,'nested overlap witness')
    # FDA: all twelve observed stock sizes, as pinned in Dev130 prior source evidence.
    stocks=[1480,1440,1438,1384,1368,1371,1363,1289,1266,1238,1259,1327]
    req(sum(stocks)==16223,'FDA stock total')
    nested=[set(range(1,z+1)) for z in stocks]
    disjoint=[];start=0
    for z in stocks:disjoint.append(set(range(start+1,start+z+1)));start+=z
    req(list(map(len,nested))==list(map(len,disjoint))==stocks,'same stock sizes')
    req(len(set.union(*nested))==max(stocks)==1480 and len(set.union(*disjoint))==16223,'stock union witness')
    for extra in (1,1000):req(len(set.union(*disjoint,set(range(start+1,start+extra+1))))==16223+extra,'full period transient witness')
    # FTC: narrow FY2025 row is underdetermined as to truncation, global claim differs.
    rates=[F(20,1944),F(21,1944)]
    trunc=[F(int(x*100),100) for x in rates];nearest=[round(x,2) for x in rates]
    req(trunc==nearest==[F('0.01'),F('0.01')],'FY2025 rounding nonidentification')
    return dict(nara_common_denominator_hypothetical=list(map(str,ds)),nara_actual_denominator_identified=False,
        usgs_hypothetical_unrounded_values=[239999,240001],usgs_actual_rounded_convention_identified=False,
        fda_child_union_witnesses=[314,137],fda_stock_union_witnesses=[1480,16223],fda_full_period_union_upper_identified=False,
        ftc_FY2025_exact_adjusted_rates=list(map(str,rates)),ftc_round_to_nearest=list(map(str,nearest)),ftc_truncation=list(map(str,trunc)),ftc_actual_derivation_identified=False)
def report():
    vals=[read_pin(R/name,p) for name,p in PINS.items()]
    draft,receipt,fda,ftc=vals;reviews=read_pin(LOCAL,LPIN)
    req([x['id'] for x in draft]==[x['id'] for x in reviews]==[x['challenge_id'] for x in receipt['challenge_scopes']],'challenge review roster')
    req(len(reviews)==16 and len(receipt['local_author_key'])==48,'review counts')
    req(all(set(x)=={'id','reported_vs_computed','unsupported_reason','prospective_change'} for x in reviews),'review schema')
    req(fda['reference']['monthly_pending_sum']==16223 and fda['reference']['annual_approvals']==689,'FDA evidence')
    req(ftc['reference']['FY2025']['agency_counts']==[20,21] and ftc['reference']['FY2025']['adjusted_transactions']==1944,'FTC evidence')
    out=dict(schema='v36_dev143_author_semantic_second_pass_v1',parent_draft_pins=PINS,second_pass_sha256=LPIN,reviews=reviews,
        prospective_changes=[dict(id=x['id'],proposed=x['prospective_change']) for x in reviews if x['prospective_change'] is not None],
        exact_constructive_witnesses=witnesses(),challenge_count=16,statement_count=48,reviewed_by_author_again=True,
        historical_labels_unchanged=True,independent_semantic_review=False,human_reference=False,independence_verified=False,legal_clearance=False,candidate_dispatch_authorized=False,scientific_admission=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
    return out
if __name__=='__main__':print(json.dumps(report(),indent=2,sort_keys=True))
