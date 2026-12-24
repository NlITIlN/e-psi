import hashlib,json,unittest
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent
class Dev221(unittest.TestCase):
    def test_receipt_scope_and_source_binding(self):
        p=P/"evidence/v37_dev221_measure_provenance.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"6f2e4f381a3a676ef11a59d011988e40bc64f143445078df3da3da570f518bdf")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        old=json.loads((P/"evidence/v37_dev204_transient_pdf_fingerprints.json").read_bytes())
        self.assertEqual([x["slot"] for x in d["rows"]],["S01","S02"])
        a,b=d["rows"];self.assertEqual(a["prior_hash"],old["rows"][1]["sha256"]);self.assertEqual(b["prior_hash"],old["rows"][2]["sha256"])
        self.assertFalse(a["hash_reverified"]);self.assertTrue(b["hash_reverified"])
        self.assertEqual(F(b["variance_exact_from_display"]),(F(b["result_display"])-F(b["target_display"]))/F(b["target_display"]))
        self.assertEqual(round(100*F(b["variance_exact_from_display"])),11)
        self.assertFalse(b["publication_chronology_verified"])
        self.assertTrue(d["no_new_slots"]);self.assertEqual(d["scientific_actual_n"],0)
        for k in ("raw_persisted","external_dispatch","source_use_adopted","formal_legal_clearance","independence_verified","model_training","calibration_access","holdout_access"):self.assertIs(d[k],False)
if __name__=="__main__":unittest.main()
