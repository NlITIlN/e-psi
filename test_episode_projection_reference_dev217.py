import hashlib,json,unittest
from pathlib import Path
from episode_projection_reference_dev217 import verify
P=Path(__file__).resolve().parent
class Dev217(unittest.TestCase):
    def test_receipt_and_independent_enumeration(self):
        p=P/"evidence/v37_dev217_episode_projection_reference.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"57fbbf8bb118af3eb5c11694f90fb8058c474cc295ad414054f72a16f0189cb3")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        z=verify();self.assertEqual(z,d["result"])
        self.assertEqual((z["cases"],z["zero_recognized_cases"],z["observed_receipt_with_zero_recognized_cases"],z["full_partial_cases"],z["full_final_with_error_cases"]),(5619,75,936,480,243))
        self.assertEqual((z["historical_ids_closed"],z["scientific_actual_n"],d["new_model_calls"]),(0,0,0))
        for k in ("scientific_admission","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
