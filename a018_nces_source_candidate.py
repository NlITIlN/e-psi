"""A018 source-only provisional candidate, exact PDF archived off-Git; not admitted."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,canonical_url
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a018_nces_source_candidate.json'
LEDGER={'schema': 'v36_a018_nces_candidate_v1', 'retrieved_utc': '2026-12-23T07:16:14.582103+00:00', 'http_status': 200, 'raw_pdf_bytes': 425315, 'raw_pdf_sha256': 'b43d7b42470757c64aaa44fe0f92a7452caf826fbc4f888c689683bae3dac3ea', 'source_anchors': {'public_definition': 'page 1', 'national_scope_and_imputation': 'page 2 and footnote 5 page 8', 'private_measure': 'page 7 and footnote 22 page 8', 'upstream': 'EDFacts file 150 DG695 and file151 DG696, 2021–22; PSS 2021–22 table13; Digest 2023 table219.46'}, 'rights': {'policy': ['https://www.ed.gov/about/contact-us/faqs/Publications', 'https://www.ed.gov/about/ed-overview/required-notices/website-policies/copyright-status-notice', 'https://nces.ed.gov/statprog/styleguide/pdf/styleguide_body.pdf'], 'scope': 'attributed public agency factual summary only; policy expressly distinguishes www.ed.gov website from other sites, Department-issued publications FAQ supports noncommercial attribution subject to exceptions; no blanket full PDF redistribution or legal clearance', 'third_party_material_not_reused': True}, 'lineage': {'upstream_components': ['EDFacts_ACGR_public_series', 'PSS_private_school_universe_survey'], 'known_registry_nces_acgr_root_not_found': True, 'exclude_future_calibration_holdout': True, 'composite_family_count': 1, 'independence_verified': False, 'lineage_reviewed_means_internal_scope_review_only': True}, 'scientific_admission': False, 'scientific_acceptance': False, 'model_training': False, 'human_gold': False, 'external_real_source_review': False, 'prior_screen': 'pending actual Dev56/A017 predecessor; no dispatch', 'candidate': {'root': 'nces_coe2024_acgr_edfacts_pss_measure_contrast', 'aliases': ['NCES COE 2024 ACGR public and private PSS measure', 'EDFacts ACGR 2021-22 and PSS 2020-21'], 'source_urls': ['https://nces.ed.gov/programs/coe/pdf/2024/coi_508c.pdf', 'https://nces.ed.gov/programs/coe/indicator/coi', 'https://nces.ed.gov/pubs2024/2024144.pdf'], 'source_text': 'Selected factual summary based on the National Center for Education Statistics, Condition of Education 2024, High School Graduation Rates (pages 1–2 and 7–8). US public high school adjusted cohort graduation rate (ACGR) was displayed as 80 percent in school year 2011–12, and 87 percent in 2021–22. The later national figure covers all 50 states and DC and incorporates imputation for unavailable New Mexico and Oklahoma state data. The four-year public measure starts from students entering grade 9 for the first time, adds students arriving from abroad or transferring into the cohort, and subtracts those transferring out, emigrating, or dying. The qualifying graduates earn a regular diploma within four years, or a state-defined alternate diploma for students with the most significant cognitive disabilities. NCES reports no ACGR for private schools; a separate Private School Universe Survey statistic says about 96 percent of private-school 12th graders enrolled in fall 2020 graduated in 2020–21, regardless of when they entered ninth grade. The selected summary provides no national cohort headcounts or unrounded rates. The two statistics have different denominators, observation periods and definitions.', 'template_ids': ['a018_nces_cohort_measure_imputation_v1', 'nces_edfacts_acgr_series', 'nces_pss_private_graduation_series'], 'template_skeleton': 'adjusted grade nine cohort versus grade twelve private measure, imputed public national vs missing state, displayed change and toy cohort adjustment', 'lineage_reviewed': True, 'source_snapshot_sha256': 'b43d7b42470757c64aaa44fe0f92a7452caf826fbc4f888c689683bae3dac3ea'}}
ROOT=LEDGER['candidate']['root']
RAW_SHA=LEDGER['candidate']['source_snapshot_sha256']
SUMMARY=LEDGER['candidate']['source_text']

def candidate():
    import copy
    return copy.deepcopy(LEDGER['candidate'])

def build():
    import copy
    return copy.deepcopy(LEDGER)

def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError('candidate artifact mismatch')
    return d

def block():
    c=candidate()
    return dict(root=ROOT,aliases=c['aliases'],urls=sorted({canonical_url(u) for u in c['source_urls']}),normalized_content_sha256=sorted({digest(c['source_text']),digest(c['template_skeleton'])}),templates=c['template_ids'],core=False,scientific_admission=False)
if __name__=='__main__':
    b=canonical(build());PATH.open('xb').write(b);print(sha(b))
