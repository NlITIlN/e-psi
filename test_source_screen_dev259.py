import unittest,json
from pathlib import Path
import source_screen_dev259 as s
from eval_exclusion_reference import canonical_url

P=Path(__file__).resolve().parent
def prior():return dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def cand(*urls):return {"source_urls":list(urls)}
class TestDev259(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=s.load()
    def test_exact_replay(self):self.assertEqual(self.d,s.build())
    def test_discovery_coverage(self):
        self.assertEqual(self.d["counts"]["search_occurrences"],139)
        d=s.get(256)
        for r in d["rows"]:
            for u in r["source_result_urls"]+r["additional_urls"]:
                matches=[z for z in self.d["records"] if (z["raw_sha256"]==s.hashlib.sha256(u.encode()).hexdigest() if s.sensitive(u) else z["raw"]==u)]
                self.assertEqual(len(matches),1)
                self.assertIn({"origin":"dev256_search","kind":"header" if u in r["source_result_urls"] else "inline","slot":r["slot"]},matches[0]["occurrences"])
    def test_nonce_redacted(self):
        zs=[z for z in self.d["records"] if z["redacted"]]
        self.assertEqual(len(zs),1)
        z=zs[0];self.assertIsNone(z["raw"]);self.assertIsNone(z["canonical"])
        self.assertNotIn("?",z["redacted_host_path"])
        self.assertNotIn("#",z["redacted_host_path"])
        self.assertRegex(z["raw_sha256"],r"^[a-f0-9]{64}$")
        self.assertIn("dev259_redacted_path:"+z["raw_sha256"],s.apply_reservations(cand(z["redacted_host_path"]),prior())["linked_collisions"])
    def test_sensitive_detector(self):
        for key in ["_rt_nonce","nonce","_wpnonce","%6Eonce","X-Amz-Signature","api_key","access_token","auth_token","sessionid"]:
            self.assertTrue(s.sensitive("https://example.invalid/path?"+key+"=fictional"))
        self.assertFalse(s.sensitive("https://example.invalid/path?year=2024"))
    def test_family(self):
        u="https://www.gov.uk/government/publications/natural-england-key-performance-indicator-information/natural-england-key-performance-indicator-information-2024-to-2025"
        r=s.apply_reservations(cand(u),prior())
        self.assertIn(s.root("G13"),r["direct_collisions"])
        self.assertIn("dev253_defra_shared_parent_precaution",r["linked_collisions"])
    def test_linked_attachment(self):
        u="https://www.acas.org.uk/sites/default/files/2025-07/tables-helpline-data-Jan-to-Mar-2025.xlsx"
        r=s.apply_reservations(cand(u),prior())
        self.assertIn(s.root("G01"),r["direct_collisions"])
        self.assertIn("dev253_dbt_shared_parent_precaution",r["linked_collisions"])
    def test_search_only_not_family(self):
        family={z["canonical"] for z in self.d["records"] if z["family_roots"]}
        z=next(z for z in self.d["records"] if z["source_roots"]==[s.root("G07")] and z["canonical"] not in family)
        r=s.apply_reservations(cand(z["raw"]),prior())
        self.assertIn(s.root("G07"),r["direct_collisions"])
        self.assertNotIn("dev253_defra_shared_parent_precaution",r["linked_collisions"])
    def test_policy_not_collision(self):
        for u in s.POLICY:self.assertEqual(s.apply_reservations(cand(u),prior()),prior())
    def test_same_host_not_generalized(self):
        self.assertEqual(s.apply_reservations(cand("https://www.gov.uk/fictional-unrelated-dev259"),prior()),prior())
    def test_preserve_prior(self):
        a=prior();a.update(excluded=True,direct_collisions=["old"],linked_collisions=["old_link"])
        r=s.apply_reservations(cand("https://example.invalid/unknown"),a)
        self.assertEqual(a,r)
    def test_prior_admission_rejected(self):
        for k in ["admitted","independence_verified"]:
            a=prior();a[k]=True
            with self.assertRaises(ValueError):s.apply_reservations(cand("https://example.invalid"),a)
    def test_all_nonredacted_search_tokens_blocked(self):
        for z in self.d["records"]:
            if z["source_roots"]:
                r=s.apply_reservations(cand(z["raw"]),prior())
                self.assertTrue(set(z["source_roots"])<=set(r["direct_collisions"]))
                self.assertFalse(r["admitted"] or r["independence_verified"])
