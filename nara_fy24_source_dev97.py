"""NARA FY2024 source candidate; source-only, no added independent root or dispatch."""
import html,re
from fractions import Fraction as F
from b_runner_dev01 import BASE,sha,strict_json,canonical
from source_denominator_dev96 import registry
ROOT="nara_fy2024_annual_performance_catalog_digitization"
URL="https://www.archives.gov/files/about/plans-reports/performance-plan/nara-annual-performance-report-fy24-final01172025.pdf"
POLICY="https://www.archives.gov/global-pages/privacy.html"
PDF="nara_fy2024_performance_candidate_20261223.pdf"
POLICY_FILE="nara_privacy_use_policy_20261223.html"
PDF_SHA="77d034a2e3ed9e73545b75f44274c62a584143f5d7d58aa4f8ad9620297a6c1b"
POLICY_SHA="fd049b283a3314cf464bea2ffb57520ed9d2c8164fef903d4a638e5bc04a50d2"
PAGE_PINS={4:"d48438b0dc0a8ed329d4d772b8884ab42b2ac2e14ce1b0e3184da4f3405c89b1",
           5:"3d14e8835f7205827f88b67d7e6e869e27aeded952dee3b873c5f4f5a7a86d33"}
OUT=BASE/"evidence/v36_dev97_nara_source_candidate.json"
SUMMARY=("Own factual summary of NARA FY2024 Annual Performance Report, pages APP-4–APP-5, "
"published agency performance figures. At September 2024, unclassified archival records processed "
"were displayed as 4.8 million cubic feet and 90 percent; the percentage target was 85 percent. "
"For cumulative pages digitized and online in the Catalog, FY2023 target/actual were 225/217 million; "
"FY2024 target/actual were 320/326 million. For cumulative digital objects from partners, the "
"corresponding FY2023 values were 147/156 million and FY2024 160/197 million. For cumulative objects "
"from NARA custodial units, FY2023 target/actual were 77/58 million and FY2024 162/129 million. "
"FY2024 citizen contributions cumulative target/actual were 12.7/13.5 million. FY2026 target is 500 "
"million pages. Pages, digital objects and contributions are distinct measures; selected figures do "
"not state an exact conversion, exact unrounded quantities or an exhaustive disjoint decomposition "
"of pages into these object classes.")
def require(ok,msg):
    if not ok: raise ValueError(msg)
def verify_local(root=BASE.parent):
    import pymupdf as m
    a=(root/PDF).read_bytes();b=(root/POLICY_FILE).read_bytes()
    require(len(a)==574458 and sha(a)==PDF_SHA and a.startswith(b"%PDF-"),"PDF pin")
    require(len(b)==57095 and sha(b)==POLICY_SHA,"policy pin")
    text=" ".join(html.unescape(re.sub(r"<[^>]+>"," ",b.decode())).split())
    require("Creative Commons CC0 1.0 Universal license" in text and
            "not all materials appearing on this website are in the public domain" in text,
            "policy scope")
    d=m.open(stream=a,filetype="pdf")
    require(len(d)==26 and m.VersionBind=="2.3","PDF extraction version")
    for p,want in PAGE_PINS.items():
        s=" ".join(d[p-1].get_text(sort=True).split())
        require(sha(s.encode())==want,"normalized page extraction pin")
    s=" ".join(d[4].get_text(sort=True).split())
    for line in ("Target 140M 190M 225M 320M","Actual 150M 205M 217M 326M",
                 "Target — 134M 147M 160M","Actual — 153M 156M 197M",
                 "Target — 55M 77M 162M","Actual — 52M 58M 129M",
                 "Target — 9M 11M 12.7M","Actual 8M 9M 9M 13.5M"):
        require(line in s,"page 5 row")
    s4=" ".join(d[3].get_text(sort=True).split())
    for line in ("Target 82% 85% 85% 85%","Actual 81% 91% 90% 90%",
                 "Actual 4.6M 4.7M 4.7M 4.8M","4.8 million cubic feet",
                 "500 million pages"):
        require(line in s4,"page 4 row")
    return True
def candidate():
    return dict(root=ROOT,aliases=["NARA annual performance FY2024 Catalog objectives 1.1 and 1.2",
        "NARA catalog pages and digital objects FY2023 FY2024"],source_urls=[URL],
        source_text=SUMMARY,template_ids=["nara_fy24_catalog_measure_scope_dev97"],
        template_skeleton="FY target versus cumulative actual, pages compared to digital object counts; displayed equality does not prove component decomposition",
        lineage_reviewed=True,source_snapshot_sha256=PDF_SHA)
def arithmetic():
    # Use displayed figures only, million units within a row.
    rows=dict(pages=(225,217,320,326),partner_objects=(147,156,160,197),
              custodial_objects=(77,58,162,129),citizen_contributions=(F("11"),F("9"),F("12.7"),F("13.5")))
    out={k:dict(fy2023_actual_minus_target=str(x[1]-x[0]),
        fy2024_actual_minus_target=str(x[3]-x[2]),actual_cumulative_change=str(x[3]-x[1])) for k,x in rows.items()}
    require((197+129,156+58)==(326,214),"display equality contrast")
    # Same displayed equality permits both equality and inequality of hidden figures,
    # even assuming hypothetical nearest-million round-to-even; not actual source convention.
    w=[(F("196.9"),F("129.1"),F("326.0")),
       (F("196.9"),F("129.1"),F("326.1"))]
    require(all(tuple(round(x) for x in t)==(197,129,326) for t in w),"rounding witness")
    require(w[0][0]+w[0][1]==w[0][2] and w[1][0]+w[1][1]!=w[1][2],"nonidentification")
    return dict(displayed_within_measure=out,fy2024_percentage_target_gap_pp=5,
        arithmetic_only_object_sum_2024=326,arithmetic_only_object_sum_2023=214,
        pages_2023=217,pages_2024=326,
        hypothetical_rounding_worlds=[list(map(str,t)) for t in w],
        exact_total_decomposition_identified=False,actual_rounding_convention_identified=False,
        unit_conversion_identified=False,percentage_denominator_identified=False)
def build():
    rows,*_=registry()
    require(ROOT not in rows and all(c["root"]!=ROOT for c in rows.values()),"known root")
    return dict(schema="v36_dev97_nara_source_candidate_v1",candidate=candidate(),
        source=dict(url=URL,bytes=574458,sha256=PDF_SHA,http_status=200,content_type="application/pdf",
          retrieval_file_creation_utc="2026-12-23T20:08:20.4256823Z",
          pages_normalized_sha256={str(k):v for k,v in PAGE_PINS.items()},
          page_extraction_version="PyMuPDF 2.3",page5_visual_checked=True),
        rights=dict(policy=POLICY,bytes=57095,sha256=POLICY_SHA,http_status=200,
          retrieval_file_creation_utc="2026-12-23T20:08:57.5854862Z",
          scope="NARA-authored federal government works CC0 according to agency policy; selected institutional numeric facts and own wording only, not holdings, logos, images or unrelated third-party materials; no blanket legal clearance or external disclosure"),
        lineage=dict(known_registry_roots=24,related_series=["NARA annual performance plans/reports",
           "NARA Catalog cumulative digitization measures","NARA Catalog partner/custodial provenance"],
           boundary="NARA institutional metrics distinct from LOC FY2023 factual summary by agency and selected measure; partner overlap, broader semantic and training exposure not verified",
           graph_not_exhaustive=True,provisional_family_count=1,independence_verified=False),
        prior_screen="pending actual Dev77 full prior and Dev78 linked variant check; no dispatch",
        reference=arithmetic(),independence_verified=False,legal_clearance=False,
        human_reference=False,scientific_admission=False,scientific_acceptance=False,
        model_training=False,model_dispatch=False,holdout_access=False,calibration_access=False,
        rejected_discovery={"source":"U.S. Mint circulating coin CSV",
          "url":"https://www.usmint.gov/content/dam/usmint/data/tidy/circulating-coins.csv",
          "reason":"HTTP challenge and no original bytes; no bypass, no admission"})
if __name__=="__main__":
    verify_local()
    d=build();OUT.open("xb").write(canonical(d));print(sha(OUT.read_bytes()),d["reference"])
