import base64,hashlib,json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent/"evidence/v37_dev219_integrated_regression.json"
PIN="8d30b19ff8edca6a6d7b5b95fea04e3a8a40cc87cce13a31dc86f1f79051ece6"
def sha(b):return hashlib.sha256(b).hexdigest()
class Dev219(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_envelopes(self):
        for x in self.r["files"].values():
            b=base64.b64decode(x["base64"],validate=True)
            self.assertEqual(len(b),x["size"]);self.assertEqual(sha(b),x["sha256"])
    def test_actual_run_and_binding(self):
        d=self.r;f=d["finish"];s=d["start"]
        self.assertEqual(f["before"],f["after"]);self.assertEqual(f["before"],s["before"])
        self.assertEqual(f["before"]["head"],"b7f28498c7e88b709fc69184983de1a8f53f53b1")
        self.assertEqual(f["before"]["tracked_count"],1754);self.assertEqual(f["before"]["tracked_sha256"],"da02840aec427b0fb8afd50687400b8fb5016d64565a84bd272d04b9f6bf6ee2")
        self.assertTrue(f["fingerprint_equal"]);self.assertEqual(f["exit_code"],0)
        self.assertEqual(s["wrapper_sha256"],d["files"]["run.py"]["sha256"])
        self.assertEqual(f["stderr_sha256"],d["files"]["stderr.log"]["sha256"])
        self.assertEqual(f["stdout_sha256"],d["files"]["stdout.log"]["sha256"])
        self.assertEqual(base64.b64decode(d["files"]["exit.txt"]["base64"]),b"0")
    def test_owner_drafts_unchanged(self):
        self.assertEqual(self.r["finish"]["before"]["owner_draft_sha256"],{"docs/v36_overnight_2026-12-23_draft.md":"acc45f151206a3e1f989d6acd249823d0337b61f6e64e43dfe276459a0a96638","docs/v36_passport_supplement_2026-12-23_0855_draft.md":"9c0a02e932fdd23954f1547448b89b2689ac8d8f5f80414e48b06f95a44fc75f"})
    def test_actual_footer(self):
        d=self.r;s=base64.b64decode(d["files"]["stderr.log"]["base64"]).decode()
        self.assertRegex(s,r"Ran 1434 tests in 1070\.526s\s+OK \(skipped=1\)\s*$")
        self.assertEqual(len(re.findall(r" \.\.\. ok\s*$",s,re.M)),1433);self.assertEqual(len(re.findall(r" \.\.\. skipped ",s)),1)
        self.assertNotRegex(s,r"(?m) \.\.\. (?:ERROR|FAIL)\s*$")
        self.assertIn("test_b_quantization_dev58.TestPrecision.test_actual",d["result"]["skipped_lines"][0])
    def test_no_scope_inflation(self):
        for k in ("scientific_admission","source_dispatch","model_training","calibration_access","holdout_access"):self.assertIs(self.r[k],False)
if __name__=="__main__":unittest.main()
