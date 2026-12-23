"""F6 traceability and exact regression audit. Does not certify historic runner wiring."""
import ast, hashlib, json, pathlib, re
from fractions import Fraction as F
import sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from test_metric_denominators import projection

# Distinct evidence grades: bridge checks exercise an existing prospective
# reference; indirect helper lemmas aren't a literal implementation proof.
groups=[]
def group(section,names,functions,tests,bridge,assumptions):
    groups.append(dict(section=section,theorems=names.split(),functions=functions.split(),tests=tests.split(),
                       bridge_status=bridge,assumptions=assumptions))

group("3.1","massPartition plusWithinTotal fiveMassNormalization natMassNormalization rationalPartition rationalMassNonnegative rationalMassNormalization rationalTotalNonnegative rationalMassLeTotal rationalNormalizedRange",
      "planned_mass_dev30.py:resolve test_metric_denominators.py:weighted_masses",
      "formal/reference_f1.py test_planned_mass_dev30.py test_metric_denominators.py","exact_finite_bridge","Exclusive categories; fixed planned roster; nonnegative weights in Lean, strictly positive planned weights in RC1; positive denominator for rates.")
group("3.1","unknownJointBounds notBothUpper rationalJointNumerators rationalJointNormalized rationalNotBothUpper rationalJointSumBound",
      "planned_mass_dev30.py:joint_plus_minus","formal/reference_f1.py test_planned_mass_dev30.py","exact_finite_bridge","Shared unknown budget; indivisible per-item allocations; outer simplex bounds are not joint attainability.")
group("5.2 / 7","manskiNumerators rationalManski","bc_candidate_reference.py:loss_bounds obligation_dev23.py:future_bounds","test_bc_candidate_reference.py test_obligation_dev23.py","related_exact_reference","Positive planned denominator, count partitions, unrestricted admissible completion as stated; not a confidence interval.")
group("3.1 / 3.2 / 7","ratDivMonotone ratRatioBounds ratAddNonnegRight","planned_mass_dev30.py:resolve obligation_dev23.py:resolved_rate","formal/reference_f1.py","helper_indirect","Ordered numerators / positive divisor; helper supports ratio proofs without literal Python equivalent.")
group("3.2","rateUndefined rateDefined resolvedZero resolvedRateBound","obligation_dev23.py:resolved_rate obligation_dev23.py:weighted_commitment","formal/reference_f1.py test_obligation_dev23.py","exact_finite_bridge","Zero denominator not numeric zero; only resolved statuses for breach denominator.")
group("2.1 / 7","coverageOrder","packet_contract_dev29.py:summarize packet_partial_dev34.py:summary","test_packet_contract_dev29.py test_packet_partial_dev34.py","related_exact_reference","Finite stage nesting by supplied counts; cannot prove access control or semantic quality.")
group("8.2","earlyRankGate","r13_calibration_contract.py:finite_threshold","formal/reference_f5.py test_r13_calibration_contract.py","exact_finite_bridge","Valid 1-based rank; explicit early entries; not statistical coverage.")
group("4.2","bayesDenNonnegative bayesDenInterior bayesDefined bayesRange bayesComplement bayesLRNeutral bayesUndefinedBoundary bayesCertain bayesZero bayesDenPositiveOnDomain t19BayesExact t19PositiveExact",
      "step3_r05_r06_suite.py:bayes_posterior bc_candidate_reference.py:b_oracle","formal/reference_f2.py test_step3_repairs.py test_bc_candidate_reference.py","finite_numeric_bridge","Valid prior and LR domain incl. zero LR except p=1,LR=0; observed likelihood must be identified; float comparison is not exact program equivalence.")
group("4.2 / 9.2 T19","t19NearestIndex exactMidpointNeighbors exactMidpointEven exactMidpointUniqueEven adjacentNearestLeft adjacentNearestRight adjacentMidpoint outsideLeftCannotBeat outsideRightCannotBeat halfEvenCellClosedIntervalEven halfEvenCellClosedIntervalOdd ratLeLt ratLtLe ratStrictMidpoint rationalEvenIntersection rationalOddIntersection",
      "bc_candidate_reference.py:rounded step3_r05_r06_suite.py:round_to_grid formal/reference_f2_interval.py:rounded_interval",
      "formal/reference_f2.py formal/reference_f2_interval.py test_b_rounding_attainment_dev03.py","exact_finite_bridge_legacy_counterexample","Exact Fraction inputs, grid 1/n, tie-to-even, certified intervals; earlier legacy float midpoint disagreements preserved; no implicit error radius.")
group("5.1","aExactImpliesTriage aTriageNotExact aExactLeTriage aAggregateExactLeTriage","a_pilot_reference.py:audit","formal/reference_f3.py test_a_pilot_reference.py test_v36_reviewer_reference.py","exact_finite_bridge","Valid four-class predictions, balanced per-family illustrative case; triage vs four-class ranking not evidence of population performance; refusals/missing separate.")
group("5.2","cInteractionSwapU cInteractionZeroEqualEffects cInteractionPositive cInteractionInterval cRobustPositive","bc_candidate_reference.py:did_bounds","formal/reference_f3.py test_bc_candidate_reference.py","exact_finite_bridge","Fixed Z,U order; interval bounds are outer unless exact joint admissibility established.")
group("5.2","cCoordinatesInverse cMarginalCartesianNotJoint cInverseCoordinates cCoordinatesInjective","c_joint_completion_dev12.py:pair c_joint_completion_dev12.py:inverse c_joint_completion_dev12.py:attainable","formal/reference_f3.py test_c_joint_completion_dev12.py","exact_finite_bridge","Exact rational coordinates; marginal extrema can be incompatible; no equal completion probability.")
group("6.1 / 6.4","ratAbsNonneg ratAbsDominates ratAbsTriangle ratAbsDifferenceBound absDiffSumBounds totalVariationBounds contrastTriangle","panel_identification_dev24.py:tv trajectory_dev21.py:half_l1","formal/reference_f4.py test_panel_identification_dev24.py","helper_indirect","Nonnegative normalized paired masses for TV; scalar algebra helpers support complex properties.")
group("6.1","mixtureMassPreserved mixtureNormalized missingPositiveBlocks zeroWeightMissingNeutral","static_mixture_dev26.py:mixture",
      "formal/reference_f4.py test_static_mixture_dev26.py","exact_finite_bridge","Fixed normalized weights; absent positive-weight stratum blocks; totals proof not full vector extraction.")
group("6.2","ratSquareNonnegative normHNonnegative residualDotIdentity olsDegenerate olsOrthogonal sseShift olsMinimizes antisymmetry antisymmetryDiagonal ratSquarePositive olsUniqueMin radialOffDiagonalNonnegative radialDiagonalBound radialDiagonalCertain radialEntryUpper radialRowUpper radialProbabilityRow dotAppend normAppend dotNormAppend olsUpper olsClipExampleExact olsClipExampleBelowBound olsClipExampleResidualChanges",
      "test_metric_denominators.py:projection formal/reference_f4.py:ols",
      "formal/reference_f4.py test_metric_denominators.py test_v36_reviewer_reference.py formal/reference_f6.py",
      "reference_only_historical_wiring_unavailable","Finite exact Frobenius pairing; valid stochastic P and probability b; separate raw vs feasible constrained estimands, norm>0; R=E−Eᵀ not E; no actual historic Ψ*/R13 output path.")
group("6.3","turnCompletionExists firstUsefulCompletedInSupport supportFirstUsefulAttainable firstUsefulSupportExact","friction_dev19.py:first_useful friction_dev19.py:first_useful_direct",
      "formal/reference_f4.py test_friction_dev19.py","exact_finite_bridge","Independent admissible binary turn completion; sentinel h+1 not measured latency; usefulness semantics R10 open.")
group("6.3","optionDeviationUndefined optionDeviationRange","test_metric_denominators.py:normalize_options options_window_dev16.py:analytical",
      "formal/reference_f4.py test_options_window_dev16.py test_metric_denominators.py","exact_finite_bridge","Known nonempty incidence denominator and valid probability share; full joint option completion only finite evidence.")
group("6.4","scalarPathNetBound vectorPathNetBound contrastChangeBound deltaChangeMassBound deltaChangeTwoBound","trajectory_dev21.py:half_l1 trajectory_dev21.py:deltas trajectory_dev21.py:dp",
      "formal/reference_f4.py test_trajectory_dev21.py","exact_finite_bridge","Aligned coordinate trajectories; same horizon for averaged comparison; per-step contrasts use four normalized distributions.")
group("6.4","convergenceZeroUndefined convergenceUpper convergenceUnboundedBelow","trajectory_dev21.py:convergence",
      "formal/reference_f4.py test_trajectory_dev21.py","exact_finite_bridge","d0=0 undefined; d0>0 and dt≥0; no finite general lower bound.")
group("6.5","aucPenaltyMonotone aucPenaltyBounds ratMaxMonotone maxPenaltyInterval panelInterval","panel_identification_dev24.py:f panel_identification_dev24.py:panel_interval",
      "formal/reference_f4.py test_panel_identification_dev24.py","exact_finite_bridge","Fixed oriented AUC and nonempty panel; component intervals supplied; simultaneous coverage not proved.")
group("8.2","finiteEarlyPartition finiteRankNoneIff finiteRankExistsIff finiteRankSpecIff sortedFiniteLength sortedFinitePerm sortedFiniteOrder tieGammaNumerator tieGammaBounds tieGammaStrict tieGammaMass",
      "r13_calibration_contract.py:finite_threshold r13_calibration_contract.py:marginal_rank",
      "formal/reference_f5.py test_r13_calibration_contract.py","exact_finite_bridge","Finite sort and rank gate; valid kth tie block; count identity only, exchangeability not implied.")
group("8.1","ppvDenNonnegative ppvDenZeroIff ppvUndefinedIff ppvRange ppvRareExample",
      "formal/reference_f5.py:run","formal/reference_f5.py","formula_only_no_production_entry","Prevalence/sensitivity/FPR in valid domains, positive denominator; example exact, actual prevalence unknown.")
group("8.3","binLowerRange binLowerFull binLowerMonoCount binLowerAntiProbability upperAcceptWeakerCount upperAcceptWeakerLimit lowerAcceptReflection lowerAcceptStrongerCount lowerAcceptWeakerLimit upperAcceptCountMono upperAcceptMissingRobust",
      "r13_exact_reference.py:binomial_tail r13_exact_reference.py:cp_accepts r13_exact_reference.py:fpr_missing_verdict_sensitivity",
      "formal/reference_f5.py test_r13_exact_reference.py test_fpr_missing_verdict.py","exact_finite_bridge","Rational Bernoulli recursion and one-sided gate comparisons; closed-form tail equality checked finitely, CP inversion/coverage and actual independence not proved.")
group("8.2 / 8.3","conditionalRiskExample","r13_exact_reference.py:two_score_risk",
      "formal/reference_f5.py test_r13_exact_reference.py test_epistemic_reference.py","exact_finite_bridge","Joint adverse/open probability different from conditional adverse; uniform held-out index only under exchangeability.")
group("8.3","urnStepNormalized urnStepBounds urnTotalNormalized","r13_exact_reference.py:beta_binomial_pmf",
      "formal/reference_f5.py test_r13_exact_reference.py","exact_finite_bridge","Positive rational beta shapes, recursion normalized; general grouped closed-form equality not formally proved.")

group("4.3","profileInverse profileReverseInverse profileInjective fourBranchControlShift fourBranchNonIdentification",
      "step3_r05_r06_suite.py:analyze_branch_design",
      "formal/reference_f6.py test_step3_repairs.py","finite_numeric_bridge","Supplied seven interior logit coordinates with baseline logit fixed; algebra over Rat and four-branch witness, no formal real log transformation or actual missing-block identification.")
group("4.3","repeatObjectiveGap repeatObjectiveMin repeatObjectiveThreeFour repeatObjectiveOnlyMinima commonControlCorrelationExample",
      "control_correlation_dev36.py:moments control_correlation_dev36.py:optimum",
      "formal/reference_f6.py test_control_correlation_dev36.py","exact_finite_bridge","Independent unit variance and equal cost only; m positive integer; exact minima 3 and 4, correlation 2/5 at 3; no observed covariance.")
group("4.3","meanQuadSquare meanQuadNonnegative meanQuadDetNecessary meanQuadPSD controlMeanPositive meanBlockPSDCondition biasMomentsBounds centeredSquaresNonnegative centeredSquaresIdentity meanCenteredIdentity blockQuadDecomposition blockQuadPSD sumProfileReplicate centeredProfileReplicate blockQuadNecessity blockQuadPSDExactly",
      "control_covariance_dev37.py:moments control_covariance_dev37.py:direct",
      "formal/reference_f6.py test_control_covariance_dev37.py","exact_finite_bridge","Six unit-variance treatments, equicorrelation tau<=1, m>0, 0<=rho<=1, exact block cross covariance delta; determinant iff quadratic nonnegative for rational vectors. Arbitrary empirical covariance not proved.")
group("6.5 / 8.3","agreementUndefined agreementUpper agreementPerfect agreementNegativeExample",
      "machine_agreement_reference.py:alpha machine_agreement_pairs.py:alpha_pairs",
      "formal/reference_f6.py test_machine_agreement_reference.py","exact_finite_bridge","Nonnegative observed disagreement, positive expected disagreement; empty/zero expected undefined; alpha upper<=1 not necessarily nonnegative. Formal ratio properties do not prove nominal coincidence extraction.")

group("1.1 / 6.5","classifiedMassBound bayesMassExact balancedAccuracyBound balancedAccuracyAttained",
      "panel_identification_dev24.py:balanced_accuracy panel_identification_dev24.py:bayes_ba panel_identification_dev24.py:tv",
      "formal/reference_f4.py test_panel_identification_dev24.py","exact_finite_bridge","Common finite support, two normalized probability vectors and balanced prior; bound is attainable for Bayes decision rule under supplied distributions only, not a population performance estimate.")

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def validate():
    ledger=json.loads((ROOT/'evidence/v36_formal_f6_lean_2026-12-23.json').read_text(encoding='utf-8'))
    axioms={}
    for line in ledger['audit_output'].splitlines():
        m=re.fullmatch(r"'EPsi\.([^']+)' depends on axioms: \[(.*)\]",line)
        if m:axioms[m[1]]=m[2].split(', ')
        else:
            m=re.fullmatch(r"'EPsi\.([^']+)' does not depend on any axioms",line)
            if m:axioms[m[1]]=[]
    audited=re.findall(r'^#print axioms EPsi\.(\w+)$',(ROOT/'formal/Audit.lean').read_text(encoding='utf-8'),re.M)
    assert len(audited)==len(set(audited))==len(axioms)==187 and set(audited)==set(axioms)
    source={}
    for f in (ROOT/'formal/EPsi').glob('*.lean'):
        for i,line in enumerate(f.read_text(encoding='utf-8').splitlines(),1):
            m=re.match(r'^theorem (\w+)\b',line)
            if m:
                assert m[1] not in source
                source[m[1]]=(f,i)
    assert set(audited)==set(source)
    rows=[];names=set()
    files={ROOT/'formal/Audit.lean',ROOT/'formal/EPsi.lean',ROOT/'docs/E_Psi_Spec_v3_6_RC1_RU.md',ROOT/'evidence/v36_formal_f6_lean_2026-12-23.json'}
    for g in groups:
        for f in g['tests']:
            p=ROOT/f;assert p.is_file(),f;files.add(p)
        for ref in g['functions']:
            f,fn=ref.split(':');p=ROOT/f;assert p.is_file(),f;files.add(p)
            tree=ast.parse(p.read_text(encoding='utf-8-sig'))
            assert any(isinstance(n,ast.FunctionDef) and n.name==fn for n in tree.body),ref
        for t in g['theorems']:
            assert t not in names and t in source,t;names.add(t)
            p,i=source[t];files.add(p)
            assert set(axioms[t])<={'propext','Quot.sound','Classical.choice'}
            # The exact statement can be opened at its pinned source line.
            rows.append(dict(theorem='EPsi.'+t,line=i,lean_file=p.relative_to(ROOT).as_posix(),
                lean_sha256=sha(p),proof_status='kernel_checked',axioms=axioms[t],
                **{k:v for k,v in g.items() if k!='theorems'}))
    assert names==set(audited)
    for name,digest in ledger['sources_sha256'].items():assert sha(ROOT/name)==digest,name
    return dict(rows=rows,source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(files)},count=len(rows),historical_runner_wiring_verified=False)

def regression():
    b=(F(4,5),F(1,5)); p=((0,1),(1,0)); equal=((F(3,4),F(1,4)),(1,0))
    u=projection(b,p,clip=False); c=projection(b,p,clip=True)
    assert u[:3]==(F(-8,17),F(-8,17),F(-1,4)) and u[3][0][1]==F(15,17)
    assert c[:3]==(F(-8,17),F(-1,4),F(-1,4)) and c[3][0][1]==F(3,4)
    assert projection(b,equal,clip=False)==projection(b,equal,clip=True)==(F(-1,4),F(-1,4),F(-1,4),((0,0),(0,0)))
    # Public peer fingerprint and correction of the point-mass counterclaim.
    u2=projection((F(3,4),F(1,4)),p,clip=False);c2=projection((F(3,4),F(1,4)),p,clip=True)
    assert u2[:3]==(F(-3,5),F(-3,5),F(-1,3)) and u2[3][0][1]==F(4,5)
    assert c2[:3]==(F(-3,5),F(-1,3),F(-1,3)) and c2[3][0][1]==F(2,3)
    assert projection((F(1),F(0)),((1,0),(1,0)),clip=False)==(F(0),F(0),F(0),((0,0),(0,0)))
    assert projection((F(1),),((F(1),),),clip=False) is None
    return dict(reference_only=True,actual_historical_export_verified=False,raw_R01=str(u[3][0][1]),clipped_R01=str(c[3][0][1]),
                boundary_equality_control='both zero',public_peer_raw_R01=str(u2[3][0][1]),public_peer_clipped_R01=str(c2[3][0][1]),point_mass_counterexample='a=0')

def profile_regression():
    from step3_r05_r06_suite import analyze_branch_design
    from control_correlation_dev36 import moments,optimum
    from control_covariance_dev37 import checks
    from machine_agreement_reference import alpha
    from machine_agreement_pairs import alpha_pairs
    from itertools import product
    from math import isclose
    a=analyze_branch_design(['T+','T-','F+','F-','W+','W-','C'])
    b=analyze_branch_design(['T+','T-','F+','F-'])
    assert a['rank']==7 and b['rank']==4 and a['full_rank'] and not b['full_rank']
    assert {'g_T','g_F'}<=set(b['identifiable_params']) and not {'b_T','b_F'} & set(b['identifiable_params'])
    assert b['B_TF_contrast']['identifiable'] and isclose(b['B_TF_contrast']['var_over_sigma2'],1)
    assert optimum(F(0))==(3,4)
    for m in range(1,101):
        j=moments(F(0),m)['objective'];assert j>=F(15,2) and (j==F(15,2))==(m in (3,4))
    assert moments(F(0),3)['bias_correlation']==F(2,5)
    cov=checks()
    agree=0
    for v in product((0,1,None),repeat=6):
        rows=[v[:2],v[2:4],v[4:]]
        got=alpha(rows);assert got['alpha']==alpha_pairs(rows)
        if got['alpha'] is not None:
            assert F(got['alpha'])<=1
        agree+=1
    assert alpha([(0,1)]*2)['alpha']=='-1/2'
    assert alpha([(0,0)]*9+[(1,1)]*9+[(0,1)]*2)['alpha']=='161/200'
    assert alpha([(0,0)]*2)['alpha'] is None
    return dict(design_ranks=[a['rank'],b['rank']],independent_repeat_candidates=100,
                covariance_reference=cov,agreement_exact_cases=agree,alpha_rare='-1/2',alpha_pooled='161/200')

if __name__=='__main__':
    data=validate();data['projection_fingerprint']=regression();data['profile_regression']=profile_regression()
    print(json.dumps(data,ensure_ascii=False,indent=2))
