import hashlib,json,unittest
from pathlib import Path
from seen_cache_dev55 import unknown
from source_screen_dev205 import load,apply_reservations,policy_exposure
NO=dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def c(url=None,hash=None):
    v=unknown()
    if url:v["source_urls"]=[url]
    if hash:v["source_snapshot_sha256"]=hash
    return v
class Dev205(unittest.TestCase):
    def test_pins_counts(self):
        d=load()
        self.assertEqual(d["counts"],dict(slots=15,exact_urls=56,canonical_urls=43,hashes=2,policy_urls=8,unknown_domains=3))
        self.assertEqual(len(d["rows"]),15)
        self.assertEqual(sum(r["unknown_exposure"] for r in d["rows"]),3)
        self.assertEqual(d["scientific_actual_n"],0)
    def test_gsa_alias_and_hash_links(self):
        d=load();r=d["rows"][0]
        for u in r["urls"]:
            a=apply_reservations(c(u),NO)
            self.assertIn(r["root"],a["direct_collisions"])
            self.assertIn(d["rows"][1]["root"],a["linked_collisions"])
            self.assertFalse(a["admitted"])
        self.assertEqual(apply_reservations(c(hash=r["raw_hashes"][0]),NO)["direct_collisions"],[r["root"]])
    def test_unknown_domain_and_lookalikes(self):
        self.assertEqual(apply_reservations(c("https://research.peacecorps.gov/other"),NO)["linked_collisions"],["dev199_fy2024_slot_s04"])
        for u in ("https://peacecorps.gov.evil.invalid/","https://fakepeacecorps.gov/","https://peacecorps.gov:444/","https://unrelated.invalid/"):
            self.assertEqual(apply_reservations(c(u),NO),NO)
    def test_cross_link_and_policy_not_source(self):
        r=next(x for x in load()["rows"] if x["slot"]=="O03")
        a=apply_reservations(c(r["urls"][0]),NO)
        self.assertEqual(a["direct_collisions"],[r["root"]])
        self.assertEqual(a["linked_collisions"],["dev199_fy2024_slot_o02"])
        self.assertEqual(apply_reservations(c("https://www.gsa.gov/website-information/website-policies"),NO),NO)
    def test_prior_preserved(self):
        pre=dict(NO,excluded=True,direct_collisions=["old"],linked_collisions=["old_related"])
        self.assertEqual(apply_reservations(c("https://unrelated.invalid/"),pre),pre)
        with self.assertRaises(ValueError):apply_reservations(c(),dict(NO,admitted=True))
if __name__=="__main__":unittest.main()
