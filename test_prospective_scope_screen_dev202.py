import collections, hashlib, json, unittest
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
class Dev202(unittest.TestCase):
    def setUp(self):
        p=P/"evidence/v37_dev202_scope_screen.json";self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"90694f87df49cc226d7e5e0bb9b349adeb3874571a93f078f929d9b5ea20f19e")
        self.d=json.loads(p.read_bytes());self.rows=self.d["rows"]
    def test_pins_and_fixed_order(self):
        for k,v in self.d["prior_pins"].items():self.assertEqual(hashlib.sha256((P/k).read_bytes()).hexdigest(),v)
        r=json.loads((P/"evidence/v37_dev199_prospective_roster.json").read_bytes())["slots"]
        self.assertEqual([x["slot"] for x in self.rows],[x["id"] for x in r])
    def test_status_distribution(self):
        self.assertEqual(collections.Counter(x["status"] for x in self.rows),{"genre_scope_potential":5,"not_confirmed":6,"unknown_exposure":3,"out_of_scope_confirmed":1})
        r={x["slot"]:x for x in self.rows}
        self.assertEqual([x["slot"] for x in self.rows if x["status"]=="genre_scope_potential"],["S01","S02","O02","O03","I05"])
        self.assertEqual(r["I01"]["status"],"out_of_scope_confirmed")
        self.assertEqual(r["O05"]["status"],"not_confirmed")
        self.assertIn("byte equality",r["S01"]["version_status"])
    def test_linked_depth_and_no_new_search(self):
        a=json.loads((P/"evidence/v37_dev200_discovery_wave1.json").read_bytes())
        b=json.loads((P/"evidence/v37_dev201_discovery_continuation.json").read_bytes())
        seen={x["url"] for x in a["results_in_provider_order"]}|{x["url"] for w in b["waves"] for x in w["results"]}
        used={u for r in self.rows for u in r.get("urls",[])}
        self.assertEqual(used-seen,set(self.d["new_followed_links"]))
        self.assertEqual(len(seen|used),53)
        self.assertEqual(self.d["possible_link_pairs"],[["O02","O03"],["S01","S02"]])
    def test_no_admission_or_claimed_originals(self):
        self.assertEqual(self.d["scope_potential_count"],5)
        self.assertEqual(self.d["admitted_candidate_count"],0)
        self.assertEqual(self.d["scientific_actual_n"],0)
        for r in self.rows:
            self.assertIsNone(r["original_hash"])
            for k in ("scientific_admitted","rights_verified","independence_verified"):self.assertIs(r[k],False)
            self.assertIs(r["seen"],True)
        for key in ("reference_gold","external_dispatch","model_training","calibration_access","holdout_access"):self.assertIs(self.d[key],False)
if __name__=="__main__":unittest.main()
