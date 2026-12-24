import unittest,json
from pathlib import Path
import ab_observation_dev274 as s
import ab_empty_envelope_dev275 as e
class TestDev274and275(unittest.TestCase):
    def test_strict_replay(self):self.assertEqual(s.build(),json.loads(s.RECEIPT.read_bytes()))
    def test_actual_complete(self):
        d=s.build();self.assertEqual(len(d["rows"]),32);self.assertEqual(d["stop_reason"],"completed");self.assertTrue(d["server_exited"]);self.assertEqual(len({r["http_sha256"] for r in d["rows"]}),32);self.assertTrue(all(r["cache_n"]==0 for r in d["observed_cache"]))
    def test_strict_unknown(self):
        d=s.build()
        for mode,n in (("B_exact",12),("A_annotation",16)):
            x=d["counts"][mode];self.assertEqual(x["dispatched"],n);self.assertEqual(x["technical_valid"],0);self.assertEqual(x["semantic_known"],0);self.assertEqual(x["author_xo_known"],0)
    def test_generation_separate(self):
        d=s.build();self.assertEqual(d["counts"]["A_generation"]["qualitative_review_pending"],4);self.assertEqual(d["counts"]["A_generation"]["technical_valid"],4)
    def test_diagnostic_replay(self):
        self.assertEqual(e.build(),json.loads(e.OUT.read_bytes()))
    def test_exact_empty_prefix_only(self):
        self.assertEqual(e.separate(e.PREFIX+'{"value":"1/2"}'),'{"value":"1/2"}')
        for v in (None,"",'<think>real reasoning</think>\n\n{}','prefix'+e.PREFIX+'{}',e.PREFIX,e.PREFIX+e.PREFIX+'{}','{}'):
            self.assertIsNone(e.separate(v))
    def test_all_prefixes_seen(self):
        d=e.build();self.assertEqual(sum(v["exact_empty_prefix"] for v in d["counts"].values()),32)
    def test_body_diagnostic_counts(self):
        d=e.build();self.assertEqual(d["counts"]["B_exact"]["body_exact"],1);self.assertEqual(d["counts"]["A_annotation"]["body_xo_agree"],3);self.assertEqual(d["counts"]["A_annotation"]["body_full_agree"],1)
    def test_prefix_does_not_make_fences_valid(self):
        import b_exact_oracle_dev270 as b
        from fractions import Fraction
        z=e.separate(e.PREFIX+'```json\n{"value":"1/2"}\n```');self.assertFalse(b.evaluate(z,"scalar",[Fraction(1,2)])["technical_valid"])
