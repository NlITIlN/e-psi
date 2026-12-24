import hashlib,json,unittest
from pathlib import Path
from static_adapter_reference_dev208 import verify
P=Path(__file__).resolve().parent
class Dev208(unittest.TestCase):
    def test_receipt_pins_and_actual_reference(self):
        p=P/"evidence/v37_dev208_independent_static_reference.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"0e38087840e5dcbb02cc882ea27e5bafe9d860e95719b9acb2e5976cb78736b3")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        self.assertEqual(verify(),d["result"])
        self.assertEqual((d["result"]["exact_matrix_cases"],d["result"]["negative_projection_cases"],d["result"]["clipping_would_change_alpha_cases"],d["result"]["degenerate_basis_cases"]),(181,15,4,1))
        self.assertEqual((d["result"]["mixture_cases"],d["result"]["complete"],d["result"]["masked"]),(147,51,96))
        self.assertEqual(d["result"]["historical_ids_closed"],0)
        self.assertEqual(d["result"]["scientific_actual_n"],0)
        for k in ("scientific_admission","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
