import collections, hashlib, json, unittest
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
class Dev200(unittest.TestCase):
    def test_receipt(self):
        p=P/"evidence/v37_dev200_discovery_wave1.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"613e5d64869986ece5c6286800f4ca470e8de97fe77a393706c8445b72dac97e")
        d=json.loads(p.read_bytes()); r=P/"evidence/v37_dev199_prospective_roster.json"; roster=json.loads(r.read_bytes())
        self.assertEqual(d["parent_roster_sha256"],hashlib.sha256(r.read_bytes()).hexdigest())
        self.assertEqual(d["query_batch"],[x["query"] for x in roster["slots"][:3]])
        self.assertEqual(len(d["results_in_provider_order"]),10)
        self.assertEqual(len({x["url"] for x in d["results_in_provider_order"]}),10)
        self.assertEqual(collections.Counter(x["slot"] for x in d["results_in_provider_order"]),{"S01":6,"S02":2,"S03":2})
        for row in d["results_in_provider_order"]:
            h=urlparse(row["url"]).hostname; slot=next(x for x in roster["slots"] if x["id"]==row["slot"])
            self.assertTrue(h==slot["domain"] or h.endswith("."+slot["domain"]))
        self.assertEqual(d["scientific_actual_n"],0)
        self.assertEqual(d["candidate_count"],0)
        for k in ("independence_verified","rights_verified","model_training","calibration_access","holdout_access","source_dispatch"):
            self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
