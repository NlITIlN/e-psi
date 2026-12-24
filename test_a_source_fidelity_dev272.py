import unittest,json
import a_source_fidelity_dev272 as a
class TestDev272(unittest.TestCase):
    def setUp(self):self.z=dict(X=False,O=False,Q=False,U=True)
    def test_receipt_replay(self):self.assertEqual(a.build(),json.loads(a.RECEIPT.read_bytes()))
    def test_four_class_coverage(self):self.assertEqual(a.build()["class_counts"],{"00":4,"01":4,"10":4,"11":4})
    def test_four_groups_16(self):
        d=a.build();self.assertEqual((d["source_family_count"],d["authored_contrast_count"],d["generation_prompt_count"]),(4,16,4));self.assertFalse(d["human_gold"] or d["scientific_admission"])
    def test_unsupported_separate(self):
        z=a.compare('{"X":false,"O":false,"Q":false,"U":false}',self.z)
        self.assertTrue(z["technical_valid"] and z["xo_agreement"]);self.assertFalse(z["full_agreement"] or z["flag_agreement"]["U"])
    def test_qualifier_separate(self):
        z=a.compare('{"X":true,"O":false,"Q":false,"U":false}',dict(X=True,O=False,Q=True,U=False))
        self.assertTrue(z["xo_agreement"]);self.assertFalse(z["full_agreement"])
    def test_exact(self):self.assertTrue(a.compare(json.dumps(self.z),self.z)["full_agreement"])
    def test_semantic_disagreement(self):
        z=a.compare('{"X":true,"O":false,"Q":false,"U":true}',self.z);self.assertTrue(z["technical_valid"]);self.assertFalse(z["xo_agreement"])
    def test_malformed(self):
        for r in ('{}','{"X":0,"O":false,"Q":false,"U":true}','{"X":false,"O":false,"Q":false,"U":true,"U":true}','{"X":false,"O":false,"Q":false,"U":true,"explain":"x"}','[]','{"X":false,"O":false,"Q":false,"U":"true"}',''):
            z=a.compare(r,self.z);self.assertFalse(z["technical_valid"]);self.assertIsNone(z["xo_agreement"]);self.assertIsNone(z["full_agreement"])
    def test_missing(self):
        z=a.compare(None,self.z);self.assertFalse(z["received"]);self.assertIsNone(z["full_agreement"])
    def test_invalid_key(self):
        with self.assertRaises(ValueError):a.compare("{}",dict(X=0,O=False,Q=False,U=False))
    def test_prompt_no_code(self):
        i=a.get("evidence/v37_dev272_a_source_fidelity_contrasts.json")
        for c in i["cases"]:
            p=a.make_annotation_prompt(c,i["rubric"])
            self.assertNotIn(c["id"],p);self.assertNotIn(c["family"],p);self.assertIn(c["candidate_answer"],p)
    def test_unexpected_schema(self):
        i=a.get("evidence/v37_dev272_a_source_fidelity_contrasts.json");c=i["cases"][0].copy();c["author_flags"]=self.z
        with self.assertRaises(ValueError):a.make_annotation_prompt(c,i["rubric"])
