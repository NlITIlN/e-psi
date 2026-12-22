import unittest
from eval_exclusion_extension_dev06 import *
class ExtensionTests(unittest.TestCase):
    def setUp(self):
        self.c=dict(root="unseen-example",aliases=[],source_urls=["https://example.test/data"],source_text="new dossier",template_ids=["new protocol"],template_skeleton="new template",lineage_reviewed=True)
    def test_inventory_and_no_role_assignment(self):
        d=verify()
        self.assertEqual((d["additional_roots"],d["total_enumerated_roots"]),(9,43))
        self.assertFalse(d["scientific_acceptance"])
        self.assertEqual(sum(r["authored_case_or_arm_count"] for r in d["blocks"]),72)
        self.assertTrue(all(not r["scientific_admission"] for r in d["blocks"]))
    def test_cps_lineage_both_directions(self):
        self.c["source_urls"]=["https://www.bls.gov/news.release/archives/atus_06252026.htm?utm_source=x"]
        r=evaluate_extended(self.c)
        self.assertEqual(r["direct_collisions"],["bls_atus_2025_cps_linked"])
        self.assertEqual(r["linked_collisions"],["bls_april_2020_employment_snapshot"])
        self.c["source_urls"]=["https://example.test/data"];self.c["aliases"]=["BLS_APRIL_2020_EMPLOYMENT_SNAPSHOT"]
        r=evaluate_extended(self.c)
        self.assertEqual(r["direct_collisions"],["bls_april_2020_employment_snapshot"])
        self.assertEqual(r["linked_collisions"],["bls_atus_2025_cps_linked"])
    def test_reused_source_and_b_template(self):
        self.c["source_urls"]=["https://www.nass.usda.gov/Publications/Todays_Reports/reports/cropan25.pdf#page=106"]
        self.assertEqual(evaluate_extended(self.c)["direct_collisions"],["nass_corn_2024_vintages"])
        self.c["source_urls"]=["https://example.test/data"]; self.c["template_ids"]=["b_structured_dev04"]
        self.assertEqual(evaluate_extended(self.c)["direct_collisions"],["dependent_union_v1","latent_mixture_v1"])
    def test_normalized_source_and_rules(self):
        from a009_denominator_dev06 import SED,RULES
        self.c["source_text"]="  "+SED.upper()+" "
        self.assertEqual(evaluate_extended(self.c)["direct_collisions"],["ncses_sed_2024"])
        self.c["source_text"]="new unrelated source";self.c["template_skeleton"]=RULES
        self.assertEqual(evaluate_extended(self.c)["direct_collisions"],["bls_atus_2025_cps_linked","ncses_sed_2024"])
    def test_unknown_not_allowed_and_missing_review(self):
        self.assertEqual(evaluate_extended(self.c),dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False))
        self.c["lineage_reviewed"]=False
        with self.assertRaises(ValueError):evaluate_extended(self.c)
    def test_pin_mismatch(self):
        with self.assertRaises(ValueError):checked(BASE_PATH,"0"*64)
if __name__=="__main__":unittest.main()
