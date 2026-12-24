import hashlib, json, unittest, collections
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
F=P/"evidence/v37_dev199_prospective_roster.json"
class Dev199(unittest.TestCase):
    def setUp(self):
        self.d=json.loads(F.read_text(encoding="utf-8"))
    def test_exact_frozen_bytes(self):
        self.assertEqual(hashlib.sha256(F.read_bytes()).hexdigest(),"bf44060bafbf02567dada1238b109a2dfcb8dc2c71f34bd465198626a346266a")
    def test_roster_shape(self):
        rows=self.d["slots"]
        self.assertEqual(len(rows),15)
        self.assertEqual(collections.Counter(r["stratum"] for r in rows),{"service":5,"oversight":5,"infrastructure":5})
        for field in ("id","publisher","domain","query"):
            self.assertEqual(len({r[field] for r in rows}),15)
        for r in rows:
            self.assertEqual(set(r),{"id","stratum","publisher","domain","query","state"})
            self.assertTrue(r["query"].startswith("site:"+r["domain"]+" "))
            self.assertEqual(r["state"],"planned_no_discovery")
    def test_prior_receipts_and_no_science(self):
        self.assertEqual(len(self.d["prior_evidence_pins"]),7)
        for rel,h in self.d["prior_evidence_pins"].items():
            self.assertEqual(hashlib.sha256((P/rel).read_bytes()).hexdigest(),h)
        for k in ("scientific_admission","independence_verified","reference_gold","source_dispatch","model_training","calibration_access","holdout_access"):
            self.assertIs(self.d[k],False)
        self.assertEqual(self.d["candidate_count"],0)
        self.assertEqual(self.d["scientific_actual_n"],0)
    def test_no_direct_existing_family_publisher_domain(self):
        # Domain comparison detects exact/suffix overlap with previously registered original URLs;
        # absence of such a match is intentionally NOT proof of lineage independence.
        prior=json.loads((P/"evidence/v36_public_source_registry_dev53.json").read_text(encoding="utf-8"))
        hosts={urlparse(u).hostname for row in prior["rows"] for u in row["urls"]}
        inv=json.loads((P/"evidence/v36_dev166_development_inventory.json").read_text(encoding="utf-8"))
        hosts.update(urlparse(o["url"]).hostname for row in inv["candidates"] for o in row["originals"])
        for r in self.d["slots"]:
            h=r["domain"]
            self.assertFalse(any(x and (x==h or x.endswith("."+h) or h.endswith("."+x)) for x in hosts),h)
if __name__=="__main__":unittest.main()
