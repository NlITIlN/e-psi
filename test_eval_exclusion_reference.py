import copy,unittest
from eval_exclusion_reference import make,evaluate,canonical_url,digest,PATH,load
from intake_manifest_reference import a_roots,packet,validate
class ExclusionTests(unittest.TestCase):
    def setUp(self):
        self.d=make(a_roots())
        self.c=dict(root="new_root",aliases=[],source_urls=["https://example.test/data"],source_text="new dossier",template_ids=["new protocol"],template_skeleton="new template",lineage_reviewed=True)
    def test_inventory(self):
        self.assertEqual(self.d,load(PATH)); self.assertEqual(self.d["core_roots"],23);self.assertEqual(self.d["ancillary_roots"],11)
    def test_url_variant(self):
        self.c["source_urls"]=["http://www.science.nasa.gov/moon/facts?utm_source=x#page=1"]
        self.assertTrue(evaluate(self.c,self.d)["excluded"])
    def test_alias(self):
        self.c["aliases"]=["TOY_DISK"]
        self.assertTrue(evaluate(self.c,self.d)["excluded"])
    def test_template(self):
        self.c["template_ids"]=["B_AUTHORED_SHARED_PROTOCOL"]
        self.assertTrue(evaluate(self.c,self.d)["excluded"])
    def test_normalization(self):
        from b_transfer_reference import FAMILIES
        self.c["source_text"]="  "+FAMILIES["seal_counts_v1"]["source"].upper()+" "
        self.assertTrue(evaluate(self.c,self.d)["excluded"])
    def test_not_approval(self):
        self.assertEqual(evaluate(self.c,self.d),dict(excluded=False,collisions=[],independence_verified=False,admitted=False))
    def test_missing_provenance(self):
        for k in self.c:
            c=self.c.copy();del c[k]
            with self.assertRaises(ValueError):evaluate(c,self.d)
    def test_tampered_index(self):
        p=packet();p["A_row_registry"]["sha256"]="0"*64
        with self.assertRaises(ValueError):validate(p)
    def test_removed_root(self):
        p=packet();p["C"]["roots"].pop()
        with self.assertRaises(ValueError):validate(p)

