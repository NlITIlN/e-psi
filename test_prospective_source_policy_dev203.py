import collections, hashlib, json, unittest
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
class Dev203(unittest.TestCase):
    def setUp(self):
        p=P/"evidence/v37_dev203_source_policy_screen.json";self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"473286a9d2e83babf50ec7ff60d59d0c1ba22e204db304b38c9205b15f9bf190")
        self.d=json.loads(p.read_bytes());self.rows=self.d["rows"]
    def test_scope_and_order(self):
        p=P/"evidence/v37_dev202_scope_screen.json";self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),self.d["scope_sha256"])
        prior=json.loads(p.read_bytes())
        self.assertEqual([x["slot"] for x in self.rows],[x["slot"] for x in prior["rows"] if x["status"]=="genre_scope_potential"])
    def test_conditional_and_blocked_distinct(self):
        self.assertEqual(collections.Counter(x["status"] for x in self.rows),{"conditional_attributed_agency_facts_only":2,"reuse_unverified_blocked":3})
        self.assertEqual([x["slot"] for x in self.rows if x["status"]=="conditional_attributed_agency_facts_only"],["S01","S02"])
        self.assertTrue(all("Do not retrieve raw" in x["next_step"] for x in self.rows[2:]))
    def test_policy_urls_and_no_clearance(self):
        hosts={"S01":"gsa.gov","S02":"sba.gov","O02":"mspb.gov","O03":"osc.gov","I05":"fmc.gov"}
        for r in self.rows:
            for u in r["policy_urls"]:
                x=urlparse(u);h=hosts[r["slot"]];self.assertEqual(x.scheme,"https");self.assertTrue(x.hostname==h or x.hostname.endswith("."+h))
            for k in ("legal_clearance","persistent_raw_retention_authorized","external_dispatch_authorized","independence_verified","source_use_adopted"):
                self.assertIs(r[k],False)
        self.assertIs(self.d["raw_retrieval_performed"],False)
        self.assertEqual(self.d["scientific_actual_n"],0)
        for k in ("model_training","calibration_access","holdout_access"):self.assertIs(self.d[k],False)
if __name__=="__main__":unittest.main()
