import unittest
from seen_cache_dev55 import unknown
from source_screen_dev253 import load,apply_reservations,root,policy_exposure
NO=dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def c(url=None,rt=None):
    v=unknown()
    if url:v["source_urls"]=[url]
    if rt:v["root"]=rt
    return v
class Dev253(unittest.TestCase):
    def test_pins_counts(self):
        d=load()
        self.assertEqual(d["counts"],dict(unique_raw_or_hash=364,source_tokens=362,policy_tokens=2,ambiguous_tokens=0,redacted_tokens=0,source_canonical=281,family_canonical=73,policy_canonical=2,occurrences=439))
        self.assertEqual(len(d["slots"]),18);self.assertEqual(d["scientific_actual_n"],0)
        self.assertTrue(all(not z["redacted"] for z in d["records"]))
        self.assertEqual(sum(sum(o["origin"].startswith("dev241_discovery:") for o in z["occurrences"]) for z in d["records"]),325)
        self.assertEqual(sum(sum(o["origin"].startswith("dev243_attachment:") for o in z["occurrences"]) for z in d["records"]),47)
    def test_all_exposed_tokens(self):
        d=load()
        for z in d["records"]:
            if z["source_roots"]:
                # Direct roots are derived from canonical aliases, not just raw token.
                a=apply_reservations(c(z["raw"]),NO)
                self.assertTrue(set(z["source_roots"])<=set(a["direct_collisions"]))
                self.assertFalse(a["admitted"])
    def test_policy_not_source(self):
        for z in load()["records"]:
            if z["policy_only"]:
                a=apply_reservations(c(z["raw"]),NO)
                self.assertEqual(a,NO)
    def test_report_and_group(self):
        u="https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025"
        a=apply_reservations(c(u),NO)
        self.assertIn(root("G13"),a["direct_collisions"])
        self.assertIn("dev253_defra_shared_parent_precaution",a["linked_collisions"])
        self.assertNotIn("dev253_dbt_shared_parent_precaution",a["linked_collisions"])
    def test_exact_slug_not_host(self):
        u="https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025"
        a=apply_reservations(c(u+"/unseen-section"),NO)
        self.assertIn("dev253_report_path_precaution:"+root("G13"),a["linked_collisions"])
        for v in [u+"-unrelated",u.replace("2024-to-2025","2026-to-2027"),"https://www.gov.uk/unrelated-new-probe","https://gov.uk.evil.invalid/government/publications/natural-england-annual-report-and-accounts-2024-to-2025/unseen-section"]:
            self.assertEqual(apply_reservations(c(v),NO),NO)
    def test_charity_pdf_variant(self):
        u="https://assets.publishing.service.gov.uk/media/686bbf1781dd8f70f5de3be3/Annual_Report_2024-25.pdf"
        self.assertIn(root("G03"),apply_reservations(c(u),NO)["direct_collisions"])
    def test_sLC_filing_alias(self):
        u="https://find-and-update.company-information.service.gov.uk/company/02401034/filing-history"
        a=apply_reservations(c(u),NO);self.assertIn(root("G17"),a["direct_collisions"]);self.assertIn("dev253_hmrc_related_operations_precaution",a["linked_collisions"])
    def test_linked_method_source(self):
        u="https://www.gov.uk/government/publications/insolvency-service-enforcement-outcomes-management-information/insolvency-service-enforcement-outcomes-2024-25"
        a=apply_reservations(c(u),NO);self.assertIn(root("G11"),a["direct_collisions"]);self.assertIn("dev253_dbt_shared_parent_precaution",a["linked_collisions"])
    def test_search_only_not_family_group(self):
        d=load()
        z=next(z for z in d["records"] if z["source_roots"]==[root("G13")] and not z["family_roots"] and z["canonical"] not in {q["canonical"] for q in d["records"] if q["family_roots"]} and not any(z["canonical"].startswith(p+"/") for p in d["report_path_prefixes"]))
        a=apply_reservations(c(z["raw"]),NO);self.assertIn(root("G13"),a["direct_collisions"]);self.assertNotIn("dev253_defra_shared_parent_precaution",a["linked_collisions"])
    def test_preserve_old(self):
        pre=dict(NO,excluded=True,direct_collisions=["old"],linked_collisions=["old_related"])
        self.assertEqual(apply_reservations(c("https://unrelated.invalid/"),pre),pre)
        a=apply_reservations(c(rt=root("G02")),pre);self.assertIn("old",a["direct_collisions"]);self.assertIn("old_related",a["linked_collisions"]);self.assertIn(root("G02"),a["direct_collisions"])
    def test_prior_admission_rejected(self):
        with self.assertRaises(ValueError):apply_reservations(c(),dict(NO,admitted=True))
if __name__=="__main__":unittest.main()
