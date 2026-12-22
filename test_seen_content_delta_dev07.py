import unittest
from seen_content_delta_dev07 import *
class SeenDeltaTests(unittest.TestCase):
    def setUp(self):
        self.c=dict(root="unknown",aliases=[],source_urls=["https://example.test/data"],source_text="new dossier",template_ids=["new protocol"],template_skeleton="new template",lineage_reviewed=True)
    def test_roster(self):
        d=verify();self.assertEqual((d["known_roots"],d["known_components"]),(45,44));self.assertEqual(len(d["new_blocks"]),2);self.assertEqual(len(d["existing_root_patches"]),2)
        self.assertFalse(d["independence_claimed"])
    def test_new_template(self):
        self.c["template_ids"]=["b_new_structure_dev07"]
        self.assertEqual(evaluate_latest(self.c)["direct_collisions"],["triangle_density_v1","urn_without_replacement_v1"])
    def test_exact_a010_prompt_and_link(self):
        a=read(A_PLAN,A_PIN);row=next(r for r in a if r["root"]=="bls_atus_2025_cps_linked");self.c["source_text"]=row["payload"]["messages"][0]["content"]
        d=evaluate_latest(self.c);self.assertEqual(d["direct_collisions"],["bls_atus_2025_cps_linked"]);self.assertEqual(d["linked_collisions"],["bls_april_2020_employment_snapshot"])
    def test_no_collision_not_admission(self):
        self.assertEqual(evaluate_latest(self.c),dict(excluded=False,direct_collisions=[],linked_collisions=[],independence_verified=False,admitted=False))
if __name__=="__main__":unittest.main()
