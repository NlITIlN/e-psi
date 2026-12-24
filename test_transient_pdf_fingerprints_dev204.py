import hashlib,json,unittest
from pathlib import Path
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
class Dev204(unittest.TestCase):
    def setUp(self):
        p=P/"evidence/v37_dev204_transient_pdf_fingerprints.json";self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"6e510babc283f2e983ef813423db929fc25cba4524420078236d8b8ae8ba981c")
        self.d=json.loads(p.read_bytes());self.rows=self.d["rows"]
    def test_pins_and_scope(self):
        for k,f in (("scope_sha256","v37_dev202_scope_screen.json"),("policy_sha256","v37_dev203_source_policy_screen.json")):
            self.assertEqual(self.d[k],hashlib.sha256((P/"evidence"/f).read_bytes()).hexdigest())
        self.assertEqual([x["slot"] for x in self.rows],["S01","S01","S02"])
    def test_observed_byte_equality_not_independence(self):
        a,b,c=self.rows
        self.assertEqual([x["http_status"] for x in self.rows],[200,200,200])
        self.assertEqual(a["sha256"],b["sha256"])
        self.assertEqual(a["sha256"],"244c4165dc34c34ce392a4cf9a759bbc14e9c9fdb5db6425cd61a2771fb64be5")
        self.assertEqual(c["sha256"],"9c77f8b5315542ffee8886741ea6edf49f2074953c0186f8ff1f3dc87d20ff85")
        self.assertEqual([x["bytes"] for x in self.rows],[1689603,1689603,1778785])
        self.assertEqual([x["page_count"] for x in self.rows],[29,29,101])
        self.assertIs(self.d["gsa_alias_exact_byte_equal"],True)
        for x in self.rows:
            a,b=urlparse(x["requested_url"]),urlparse(x["final_url"]);self.assertEqual(a.hostname,b.hostname);self.assertEqual(b.scheme,"https")
    def test_keyword_signals_and_no_retention(self):
        self.assertEqual(self.rows[0]["credit_signal_pages"],{"third_party":[16,19]})
        self.assertEqual(self.rows[1]["credit_signal_pages"],self.rows[0]["credit_signal_pages"])
        self.assertEqual(self.rows[2]["credit_signal_pages"],{"licensed":[25,26,27],"third_party":[82]})
        for x in self.rows:
            for k in ("raw_persisted","source_use_adopted","image_rights_verified"):self.assertIs(x[k],False)
        for k in ("raw_persisted","rights_verified","model_training","calibration_access","holdout_access"):self.assertIs(self.d[k],False)
        self.assertEqual(self.d["scientific_actual_n"],0)
if __name__=="__main__":unittest.main()
