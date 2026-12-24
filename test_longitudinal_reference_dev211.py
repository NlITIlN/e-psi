import hashlib,json,unittest
from pathlib import Path
from longitudinal_reference_dev211 import verify
P=Path(__file__).resolve().parent
class Dev211(unittest.TestCase):
    def test_receipt_pins_and_recomputation(self):
        p=P/"evidence/v37_dev211_independent_longitudinal_reference.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"32ed51a19255d2bd617eb24c6229ed01b2e6b2ecde7665f1c31669522b8de766")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        z=verify()
        self.assertEqual(z,d["result"])
        self.assertEqual((z["fixtures"],z["labeled_completions"],z["distinct_delta_paths_total"],z["complete_fixtures"],z["complete_negative_convergence"]),(1820,9796,8286,238,8))
        self.assertEqual((z["explicit_status_controls"],z["cap_controls"],z["scientific_actual_n"],z["historical_ids_closed"]),(4,3,0,0))
        for k in ("scientific_admission","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
        self.assertEqual(d["new_model_calls"],0)
if __name__=="__main__":unittest.main()
