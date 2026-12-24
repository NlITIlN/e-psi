import hashlib,json,unittest
from pathlib import Path
from requirement_inventory_dev220 import build
P=Path(__file__).resolve().parent
class Dev220(unittest.TestCase):
    def test_inventory_matches_pinned_inputs(self):
        p=P/"evidence/v37_dev220_requirement_inventory.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"72179cec987830ba670c6d677d76f33a1f95cd11a96da95d27a5e0339760f206")
        d=json.loads(p.read_bytes());self.assertEqual(d,build())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        self.assertEqual(len(d["rows"]),14);self.assertEqual(len(d["historical_unmapped_ids"]),12);self.assertEqual(len(d["replay_stages"]),10)
        self.assertEqual((d["formal_integrated_count"],d["formal_separate_count"]),(477,5))
        self.assertEqual(d["regression"]["passed"],1433);self.assertEqual(d["regression"]["skipped"],1)
        for r in d["rows"]:
            for f,h in r["additional_evidence"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
            self.assertEqual(r["source_equivalence"],"unverified");self.assertEqual(r["scientific_status"],"not_admitted");self.assertEqual(r["historical_ids_closed"],0)
        self.assertEqual(d["scientific_actual_n"],0)
        for k in ("source_equivalence_reviewed","successor_adopted","scientific_acceptance","operational_release","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
