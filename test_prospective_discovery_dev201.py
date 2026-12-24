import collections, hashlib, json, unittest
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
class Dev201(unittest.TestCase):
    def setUp(self):
        p=P/"evidence/v37_dev201_discovery_continuation.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"5af30da1ece7267eba35942aeaf6d0c3ed34c7f3602e416f69f70fd6a70de257")
        self.d=json.loads(p.read_bytes())
        self.r=P/"evidence/v37_dev199_prospective_roster.json"
        self.w=P/"evidence/v37_dev200_discovery_wave1.json"
        self.roster=json.loads(self.r.read_bytes())["slots"]
        self.old=json.loads(self.w.read_bytes())
    def test_exact_order_and_no_substitutes(self):
        self.assertEqual(self.d["parent_roster_sha256"],hashlib.sha256(self.r.read_bytes()).hexdigest())
        self.assertEqual(self.d["prior_discovery_sha256"],hashlib.sha256(self.w.read_bytes()).hexdigest())
        self.assertEqual(self.old["query_batch"]+[q for w in self.d["waves"] for q in w["queries"]],[r["query"] for r in self.roster])
        self.assertEqual([x for w in self.d["waves"] for x in w["query_slots"]],[r["id"] for r in self.roster[3:]])
    def test_failed_result_not_false_negative(self):
        first=self.d["waves"][0]
        self.assertEqual(first["results"],[])
        self.assertEqual(first["provider_status"],"search_invoked_parser_failed_before_result_retained")
        self.assertIsNone(first["provider_error"])
        self.assertEqual(self.d["unknown_exposure_domains"],[r["domain"] for r in self.roster[3:6]])
        self.assertTrue(all("not retained" in self.d["slot_status"][x] for x in first["query_slots"]))
        self.assertIn("no returned attributable URLs",self.d["slot_status"]["O04"])
    def test_retained_urls_and_no_science(self):
        self.assertEqual([len(w["results"]) for w in self.d["waves"]],[0,14,17,10])
        rows={r["id"]:r["domain"] for r in self.roster}
        urls=[r["url"] for r in self.old["results_in_provider_order"]]
        for w in self.d["waves"]:
            for item in w["results"]:
                self.assertIn(item["slot"],w["query_slots"])
                h=urlparse(item["url"]).hostname
                self.assertTrue(h==rows[item["slot"]] or h.endswith("."+rows[item["slot"]]))
                urls.append(item["url"])
        self.assertEqual(len(urls),51)
        self.assertEqual(len(set(urls)),51)
        self.assertEqual(self.d["candidate_count"],0)
        self.assertEqual(self.d["scientific_actual_n"],0)
        for k in ("independence_verified","rights_verified","source_dispatch","model_training","calibration_access","holdout_access"):
            self.assertIs(self.d[k],False)
if __name__=="__main__":unittest.main()
