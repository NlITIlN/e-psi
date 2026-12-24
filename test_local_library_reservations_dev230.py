import unittest
from seen_cache_dev55 import unknown
from source_screen_dev230 import load, apply_reservations
from eval_exclusion_reference import canonical_url
NO=dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def c(url=None,root=None):
    v=unknown()
    if url:v["source_urls"]=[url]
    if root:v["root"]=root
    return v
class Dev230(unittest.TestCase):
    def test_exact_replay_counts(self):
        d=load();self.assertEqual(d["counts"],dict(exact_tokens=250,source_tokens=234,policy_tokens=10,ambiguous_tokens=6,source_canonical=217,policy_canonical=10,unknown_hosts=6,occurrences=265))
        self.assertEqual(len(d["slots"]),20);self.assertEqual(d["scientific_actual_n"],0)
        self.assertEqual(len({x["raw"] for x in d["records"]}),250)
    def test_all_source_urls(self):
        for x in load()["records"]:
            if not x["source_roots"]:continue
            z=apply_reservations(c(x["raw"]),NO)
            self.assertTrue(set(x["source_roots"])<=set(z["direct_collisions"]))
            self.assertFalse(z["independence_verified"]);self.assertFalse(z["admitted"])
    def test_explicit_aliases(self):
        for u in ("https://www.indypl.org/plans-policies/2024-annual-reports","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf"):
            z=apply_reservations(c(u+"#page=1"),NO)
            self.assertIn("dev225_local_library_slot_l08",z["direct_collisions"])
        self.assertIn("dev225_local_library_slot_l04",apply_reservations(c("https://www.denverlibrary.org/sites/dplorg/files/Accessible%20PDFs/Annual%20Reports/Accessible_Annual%20Report%20connect_9-23-25.pdf"),NO)["direct_collisions"])
    def test_policy_not_source(self):
        for x in load()["records"]:
            if x["policy_only"]:
                self.assertEqual(apply_reservations(c(x["raw"]),NO),NO)
    def test_unknown_host_conservative(self):
        for x in load()["records"]:
            if x["ambiguous"]:
                self.assertIsNone(x["canonical"])
                host=x["unknown_host"]
                z=apply_reservations(c("https://"+host+"/unseen-path"),NO)
                self.assertIn("dev230_unknown_exposure_host:"+host,z["linked_collisions"])
                for u in ("https://"+host+".evil.invalid/path","https://"+host+":444/path"):
                    self.assertEqual(apply_reservations(c(u),NO),NO)
    def test_prior_preserved(self):
        pre=dict(NO,excluded=True,direct_collisions=["old"],linked_collisions=["old_related"])
        self.assertEqual(apply_reservations(c("https://unrelated.invalid/"),pre),pre)
        self.assertIn("dev225_local_library_slot_l12",apply_reservations(c(root="dev225_local_library_slot_l12"),pre)["direct_collisions"])
        with self.assertRaises(ValueError):apply_reservations(c(),dict(NO,admitted=True))
if __name__=="__main__":unittest.main()

