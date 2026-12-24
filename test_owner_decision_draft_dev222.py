import hashlib,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class Dev222(unittest.TestCase):
    def test_decision_is_unadopted_and_pinned(self):
        p=P/"evidence/v37_dev222_owner_decision_draft.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"4b405ce52d9d9fde0d98b3f3c57b263947a71da4a9497ce87d7ac4d5eaba6696")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        self.assertEqual(d["owner_decision_status"],"pending");self.assertEqual(d["actual_frame"],[])
        self.assertIsNone(d["recommendations"]["elapsed_cutoff"]);self.assertEqual(d["recommendations"]["proposed_horizon"],3)
        self.assertEqual(d["scientific_actual_n"],0);self.assertEqual(d["historical_ids_closed"],0)
        for k in ("original_runner_recovered","successor_adopted","source_equivalence_reviewed","scientific_admission","external_dispatch","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
