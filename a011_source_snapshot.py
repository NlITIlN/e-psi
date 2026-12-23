"""Source snapshot ledger: A011, no scientific admission. Full raw PDF remains local."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from seen_content_delta_dev07 import evaluate_latest
from eval_exclusion_reference import digest,canonical_url
BASE=Path(__file__).parent
ROOT="usgs_mcs_lithium_series"
URL="https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-lithium.pdf"
PUBLICATION="https://pubs.usgs.gov/publication/mcs2025"
FULL_REPORT="https://pubs.usgs.gov/periodicals/mcs2025/mcs2025.pdf"
RIGHTS="https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits"
RAW_SHA="7ec5654133aa5ef64fcfd6d4d23ac64a58f06f51bf1231576ebd8f595ad9257b"
RAW_LENGTH=746901
RAW_NAME="usgs_mcs2025_lithium_candidate.pdf"
SUMMARY=("USGS Mineral Commodity Summaries, January 2025, Lithium, printed pp. 110-111. "
"Amounts use metric tons of lithium content unless indicated otherwise. "
"On p. 110 the 2024 U.S. column is estimated: mine production W; apparent consumption W; imports for consumption 3,300; exports 1,700; net import reliance >50 percent. "
"W means withheld to protect company proprietary data, not zero. Apparent consumption is production plus imports minus exports, with industry stock adjustments. "
"On p. 111 the world mine-production totals are rounded and footnote 7 excludes U.S. production: 2023 204,000 and estimated 2024 240,000. "
"Global lithium consumption is estimated at 220,000 in 2024, versus revised 170,000 in 2023 (p. 110). "
"Australia (p. 111): estimated 2024 mine production 88,000; reserves 7,000,000 with footnote 5; separate Joint Ore Reserves Committee-compliant or equivalent reserves 4.8 million; measured and indicated resources 8.9 million. "
"Do not concatenate the footnote marker 5 with 7,000,000 or the marker 7 with the rounded world totals. "
"None of these selected facts supplies the withheld exact U.S. production or apparent consumption.")
SCOPE="method-development/evaluation only; no model training; no weight updates; no downstream training-data use"
PATH=BASE/"evidence/v36_a011_source_snapshot_2026-12-23.json"
def candidate():
    return dict(root=ROOT,aliases=["usgs mcs lithium","mcs2025 lithium","usgs mineral commodity summaries lithium series"],
        source_urls=[URL,PUBLICATION,FULL_REPORT],source_text=SUMMARY,
        template_ids=["usgs_mcs_annual_commodity_profile","a011_selected_facts_v1"],
        template_skeleton="USGS MCS lithium source, table footnotes, quantity scopes, and withheld values",
        lineage_reviewed=True)
def build():
    k=candidate();old=evaluate_latest(k)
    if old["direct_collisions"] or old["linked_collisions"]:raise ValueError("known lineage collisions")
    return dict(schema="methodology_a011_source_snapshot_v1",scope=SCOPE,root=ROOT,
        verified_original=dict(filename=RAW_NAME,sha256=RAW_SHA,bytes=RAW_LENGTH,
            source_url=URL,http_status=200,content_type="application/pdf",last_modified="Fri, 31 Jan 2025 19:42:03 GMT",
            pdf_author="U.S. Geological Survey",pdf_title="mcs2025.pdf - Mineral Commodity Summaries 2025",
            page_count=2,printed_pages=[110,111],visual_pages_reviewed=True,image_xobjects=[0,0],
            snapshot_location="local project original; full document not redistributed in repository",
            library_transfer_not_exact=True),
        source_provenance=dict(publication=PUBLICATION,whole_report=FULL_REPORT,series="USGS MCS annual Lithium commodity profile",
            previous_known_usgs_water_root="usgs_earth_water",shared_agency=True,known_shared_data_root=False,independence_verified=False,
            raw_extraction_engine="PyMuPDF 2.3",raw_extraction_artifacts=[
                {"page":111,"flattened":"57,000,000","marker":"5","number":"7,000,000","marker_font_pt":6.48,"number_font_pt":10.02},
                {"page":111,"flattened":"7204,000","marker":"7","number":"204,000","marker_font_pt":6.48,"number_font_pt":10.02},
                {"page":111,"flattened":"7240,000","marker":"7","number":"240,000","marker_font_pt":6.48,"number_font_pt":10.02}]),
        rights=dict(policy=RIGHTS,credit="U.S. Geological Survey, Mineral Commodity Summaries, January 2025, Lithium, pp. 110-111",
            status="official_USGS_authored_factual_summary_only; external_price_assessment_excluded",
            third_party_price_source="Benchmark Mineral Intelligence Ltd., footnote 2",
            full_document_redistribution_cleared=False,legal_clearance_claimed=False,
            no_external_price_rows_or_contact_details_in_case_packet=True,underlying_company_government_reports_not_independently_reviewed=True),
        selected_summary=SUMMARY,selected_summary_normalized_sha256=digest(SUMMARY),
        prior_seen_check=old,candidate=k,exclude_future_calibration_holdout=True,scientific_admission=False,
        scientific_acceptance=False,model_training=False,human_gold=False,independence_claimed=False)
def verify_full_snapshot(file):
    b=Path(file).read_bytes()
    if len(b)!=RAW_LENGTH or sha(b)!=RAW_SHA or not b.startswith(b"%PDF-"):raise ValueError("exact PDF snapshot mismatch")
    return dict(bytes=len(b),sha256=sha(b))
def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError("snapshot ledger mismatch")
    return d
if __name__=="__main__":
    raw=verify_full_snapshot(BASE.parent/RAW_NAME)
    d=build();PATH.open("xb").write(canonical(d));print(raw,sha(PATH.read_bytes()))