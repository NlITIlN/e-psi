import unittest,hashlib
from pathlib import Path
import source_screen_dev267 as s
def prior():return dict(excluded=False,direct_collisions=[],linked_collisions=[],admitted=False,independence_verified=False)
def cand(*urls):return {"source_urls":list(urls)}
class TestDev267(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=s.load()
    def test_exact_replay(self):self.assertEqual(self.d,s.build())
    def test_all_search_occurrences(self):
        self.assertEqual(self.d["counts"]["search_occurrences"],194)
        for r in s.get(262)["rows"]:
            for key,kind in (("source_result_urls","header"),("additional_urls","inline")):
                for u in r[key]:
                    h=hashlib.sha256(u.encode()).hexdigest()
                    hits=[q for q in self.d["records"] if (q["raw_sha256"]==h if s.sensitive(u) else q["raw"]==u)]
                    self.assertEqual(len(hits),1)
                    self.assertIn({"origin":"dev262_search","kind":kind,"slot":r["slot"]},hits[0]["occurrences"])
    def test_redacted_analytics_paths(self):
        z=[q for q in self.d["records"] if q["redacted"]]
        self.assertEqual(len(z),7)
        for q in z:
            self.assertIsNone(q["raw"]);self.assertIsNone(q["canonical"])
            self.assertNotIn("?",q["redacted_host_path"])
            self.assertNotIn("#",q["redacted_host_path"])
            self.assertIn("dev267_redacted_path:"+q["raw_sha256"],s.apply_reservations(cand(q["redacted_host_path"]),prior())["linked_collisions"])
    def test_analytics_detection(self):
        for k in ["_searchAnalytics","%5FsearchAnalytics","nonce","_rt_nonce","access_token","X-Amz-Signature","api_key"]:
            self.assertTrue(s.sensitive("https://example.invalid/path?"+k+"=fictional"))
        self.assertFalse(s.sensitive("https://example.invalid/path?year=2025"))
    def test_ambiguous_path_not_host(self):
        z=[q for q in self.d["records"] if q["ambiguous"]];self.assertEqual(len(z),2)
        for q in z:
            h=hashlib.sha256(q["raw"].encode()).hexdigest()
            self.assertIn("dev267_ambiguous_path:"+h,s.apply_reservations(cand(q["ambiguous_path"]),prior())["linked_collisions"])
        self.assertEqual(s.apply_reservations(cand("https://www.asic.gov.au/fictional-dev267-unrelated"),prior()),prior())
    def test_mbie_family(self):
        r=s.apply_reservations(cand("https://mbienz.shinyapps.io/migration_data_explorer/"),prior())
        self.assertIn(s.root("S14"),r["direct_collisions"])
        self.assertIn("dev267_mbie_immigration_parent_precaution",r["linked_collisions"])
    def test_search_only_not_group(self):
        fam={q["canonical"] for q in self.d["records"] if q["family_roots"]}
        q=next(q for q in self.d["records"] if q["source_roots"]==[s.root("S10")] and q["canonical"] not in fam)
        r=s.apply_reservations(cand(q["raw"]),prior())
        self.assertIn(s.root("S10"),r["direct_collisions"])
        self.assertNotIn("dev267_mbie_immigration_parent_precaution",r["linked_collisions"])
    def test_exact_visa_report(self):
        r=s.apply_reservations(cand("https://www.homeaffairs.gov.au/research-and-stats/files/student-temporary-grad-program-report-june-2025.pdf"),prior())
        self.assertIn(s.root("S04"),r["direct_collisions"])
    def test_policy_not_collision(self):
        for q in self.d["records"]:
            if q["policy_only"]:self.assertEqual(s.apply_reservations(cand(q["raw"]),prior()),prior())
    def test_all_source_tokens(self):
        for q in self.d["records"]:
            if q["source_roots"]:
                r=s.apply_reservations(cand(q["raw"]),prior())
                self.assertTrue(set(q["source_roots"])<=set(r["direct_collisions"]))
                self.assertFalse(r["admitted"] or r["independence_verified"])
    def test_prior_preserved(self):
        a=prior();a.update(excluded=True,direct_collisions=["old"],linked_collisions=["old_link"])
        self.assertEqual(a,s.apply_reservations(cand("https://example.invalid"),a))
    def test_no_admission(self):
        for k in ["admitted","independence_verified"]:
            a=prior();a[k]=True
            with self.assertRaises(ValueError):s.apply_reservations(cand("https://example.invalid"),a)
    def test_unrelated_not_excluded(self):
        self.assertEqual(s.apply_reservations(cand("https://www.nzta.govt.nz/fictional-dev267-unrelated"),prior()),prior())
