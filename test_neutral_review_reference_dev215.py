import hashlib,json,unittest
from pathlib import Path
from static_adapter_dev207 import serial
from neutral_review_reference_dev215 import verify
P=Path(__file__).resolve().parent
class Dev215(unittest.TestCase):
    def test_receipt_and_frozen_prompt_key(self):
        p=P/"evidence/v37_dev215_neutral_review_checks.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"4361ab32c2e73c49ee26ca478bc06c71f608503b4e4017a01b4843f69f28a6f2")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        self.assertEqual(d["pins"]["docs/v37_dev214_neutral_review_prompt.txt"],"3fa6fe6b11aec67c360d6ebc34f0a40da8743e6154f3bc0028f6a7d49e474a08")
        self.assertEqual(d["pins"]["docs/v37_dev214_neutral_review_key.md"],"d3965bc717a149c39e445fe28798c41c1e5c02aeefaf4aad1ee9099d99a55a97")
        z=serial(verify());self.assertEqual(z,d["result"])
        self.assertEqual(z["encoding"]["one_hot"][1][1],"1");self.assertEqual(z["encoding"]["centered"][1][1],"2")
        self.assertEqual(z["box_coverage"],"19/20");self.assertEqual(z["image_coverage"],"1")
        self.assertEqual(z["same_projection_narrow"],["1/5","1/2"]);self.assertEqual(z["same_projection_sharp"],["1/5","3/5"])
        self.assertEqual(z["scientific_actual_n"],0);self.assertEqual(z["historical_ids_closed"],0);self.assertEqual(d["responders"],3)
        for k in ("original_key_changed","scientific_admission","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
