import unittest
from seen_cache_dev55 import unknown
from source_screen_dev238 import load,apply_reservations
NO=dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def c(url=None,root=None):
    v=unknown()
    if url:v["source_urls"]=[url]
    if root:v["root"]=root
    return v
class Dev238(unittest.TestCase):
    def test_pins_counts(self):
        d=load()
        self.assertEqual(d["counts"],dict(unique_raw_or_hash=633,source_tokens=597,policy_tokens=33,ambiguous_tokens=1,redacted_tokens=2,source_canonical=581,policy_canonical=24,occurrences=743))
        self.assertEqual(len(d["slots"]),18);self.assertEqual(d["scientific_actual_n"],0)
    def test_source_controls(self):
        for u,r in [("https://data.calgary.ca/w/3fy4-eztt/6wv6-hjhs?cur=T2_I97kYpV0","dev232_canadian_slot_r01"),
                    ("https://www.toronto.ca/services-payments/recycling-organics-garbage/solid-waste-reports/","dev232_canadian_slot_r15"),
                    ("https://www.canada.ca/en/environment-climate-change/services/environmental-indicators/solid-waste-diversion-disposal.html","dev235_general_method_exposure")]:
            z=apply_reservations(c(u),NO);self.assertIn(r,z["direct_collisions"]);self.assertFalse(z["admitted"])
    def test_policy_only_does_not_create_source(self):
        for x in load()["records"]:
            if x["policy_only"]:
                z=apply_reservations(c(x["raw"]),NO);self.assertEqual(z["direct_collisions"],[])
                self.assertEqual(z["linked_collisions"],["dev238_unknown_exposure_host:donneesquebec.ca"] if x["canonical"].startswith("https://donneesquebec.ca/") else [])
    def test_redacted_no_raw_query(self):
        for x in load()["records"]:
            if x["redacted"]:
                self.assertIsNone(x["raw"]);self.assertIsNone(x["canonical"]);self.assertNotIn("?",x["redacted_host_path"])
                self.assertRegex(x["raw_sha256"],r"^[0-9a-f]{64}$")
                z=apply_reservations(c(x["redacted_host_path"]),NO)
                self.assertIn("dev238_redacted_path:"+x["raw_sha256"],z["linked_collisions"])
                self.assertEqual(apply_reservations(c(x["redacted_host_path"]+"/unrelated"),NO),NO)
    def test_unknown_host_and_lookalikes(self):
        for x in load()["records"]:
            if x["ambiguous"]:
                self.assertIsNone(x["canonical"]);host=x["unknown_host"]
                self.assertIn("dev238_unknown_exposure_host:"+host,apply_reservations(c("https://"+host+"/unseen-path"),NO)["linked_collisions"])
                self.assertEqual(apply_reservations(c("https://"+host+".evil.invalid/path"),NO),NO)
                self.assertEqual(apply_reservations(c("https://"+host+":444/path"),NO),NO)
    def test_old_preserved(self):
        pre=dict(NO,excluded=True,direct_collisions=["old"],linked_collisions=["old_related"])
        self.assertEqual(apply_reservations(c("https://unrelated.invalid/"),pre),pre)
        self.assertIn("dev232_canadian_slot_r02",apply_reservations(c(root="dev232_canadian_slot_r02"),pre)["direct_collisions"])
        with self.assertRaises(ValueError):apply_reservations(c(),dict(NO,admitted=True))
if __name__=="__main__":unittest.main()


