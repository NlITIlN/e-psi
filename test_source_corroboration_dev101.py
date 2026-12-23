from unittest import TestCase
import hashlib,json
from source_corroboration_dev101 import BASE,SNAPSHOTS,verify_local,facts,checked,plain
class SourceDev101(TestCase):
    def setUp(self):
        raw=(BASE/"evidence/v36_dev101_source_corroboration.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"9498793e27c16958d1dd3879f8965257f3387e46ae4f8a5d4b51806ae216af8a")
        self.d=json.loads(raw)
    def test_exact_pins_and_scope(self):
        for f,h in self.d["pins"].items():self.assertEqual(hashlib.sha256((BASE/f).read_bytes()).hexdigest(),h)
        self.assertEqual(self.d["new_independent_families"],0)
        for k in ("legal_clearance","independence_verified","human_reference","scientific_acceptance","model_training"):
            self.assertFalse(self.d[k])
        for k in ("census","bls"):self.assertFalse(self.d[k]["historical_original_hash_available"])
        self.assertTrue(self.d["exclude_future_calibration_holdout"])
        self.assertEqual(self.d["bls"]["direct_http_status"],403)
        self.assertNotIn("snapshots",self.d["bls"])
        self.assertTrue(self.d["original_registry_unchanged"])
    def test_receipt_source_snapshot_pins(self):
        for k,(name,size,hash_,url,stamp) in SNAPSHOTS.items():
            item=self.d["census"]["snapshots"][k]
            self.assertEqual((item["file"],item["bytes"],item["sha256"],item["requested_url"],item["local_creation_msk"]),(name,size,hash_,url,stamp))
        self.assertEqual(self.d["census"]["facts"]["resident_2020"]-self.d["census"]["facts"]["resident_2010"],22703743)
    def test_wrong_role_and_hidden_text_rejected(self):
        self.assertEqual(plain(b"<script>hidden</script><p>visible</p>"),"visible")
        with self.assertRaises(ValueError):facts("April 26, 2021 CB21-CN.30 331,449,281 308,745,538 22,703,743")
        with self.assertRaises(ValueError):checked(b"some",4,"0"*64)
    def test_local_recheck_if_originals_present(self):
        # The public snapshots remain off-Git; no implicit network or substitute source.
        paths=[BASE.parent/v[0] for v in SNAPSHOTS.values()]
        if not any(p.exists() for p in paths):
            self.skipTest("current Census snapshot bytes are off-Git and not available on this host")
        self.assertTrue(all(p.exists() for p in paths))
        actual=verify_local(BASE.parent)
        self.assertEqual(actual["facts"],self.d["census"]["facts"])
        self.assertEqual(actual["snapshots"],self.d["census"]["snapshots"])
