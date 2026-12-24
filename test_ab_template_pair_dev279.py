"""Offline negative and positive controls for Dev279 paired scorer."""
import unittest
import ab_template_pair_dev279 as v
class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k=v.keys()
        cls.r={"id":"B270-01","mode":"B_exact"}
        cls.a={"id":"NE-K7","mode":"A_annotation"}
    def sc(self,x,status="ok"): return v.score(self.r,status,x,self.k)
    def test_baseline(self):
        x=v.baseline()
        self.assertEqual(len(x["pairs"]),8)
        self.assertFalse(any(y["prior"]["strict"]["valid"] for y in x["pairs"]))
        self.assertTrue(all(y["prior"]["body"]["valid"] for y in x["pairs"]))
        self.assertEqual([y["mode"] for y in x["pairs"]],["B_exact"]*4+["A_annotation"]*4)
    def test_strict_correct(self):
        x=self.sc('{"value":"9/23"}')
        self.assertEqual(x["origin"],"strict")
        self.assertTrue(x["strict"]["exact"])
    def test_strict_wrong(self):
        x=self.sc('{"value":"3/7"}')
        self.assertTrue(x["strict"]["valid"])
        self.assertFalse(x["strict"]["exact"])
    def test_exact_empty_prefix(self):
        x=self.sc('<think>\n\n</think>\n\n{"value":"3/7"}')
        self.assertFalse(x["strict"]["valid"])
        self.assertIsNone(x["strict"]["exact"])
        self.assertFalse(x["body"]["exact"])
        self.assertEqual(x["origin"],"exact_empty_prefix_diagnostic")
    def test_invalid_wrappers(self):
        for x in ['<think>reason</think>\n{"value":"9/23"}',' <think>\n\n</think>\n\n{"value":"9/23"}','```json\n{"value":"9/23"}\n```','<think>\n\n</think>\n\n<think>\n\n</think>\n\n{"value":"9/23"}','{"value":"9/23","value":"3/7"}']:
            with self.subTest(x=x):
                y=self.sc(x)
                self.assertFalse(y["strict"]["valid"])
                self.assertIsNone(y["comparable"])
    def test_unknown_not_failure(self):
        x=self.sc(None,"not_dispatched")
        self.assertIsNone(x["strict"]["valid"])
        self.assertIsNone(x["strict"]["exact"])
        self.assertIsNone(x["comparable"])
    def test_truncated(self):
        x=self.sc('{"value":"9/23"}',"truncated")
        self.assertFalse(x["strict"]["valid"])
        self.assertIsNone(x["comparable"])
    def test_format_only(self):
        old=self.sc('<think>\n\n</think>\n\n{"value":"3/7"}')
        new=self.sc('{"value":"3/7"}')
        x=v.comparison(old,new)
        self.assertEqual(x["strict_transition"],"invalid_to_valid")
        self.assertTrue(x["diagnostic_values_same"])
        self.assertFalse(new["strict"]["exact"])
    def test_content_changed(self):
        old=self.sc('<think>\n\n</think>\n\n{"value":"3/7"}')
        new=self.sc('{"value":"9/23"}')
        self.assertFalse(v.comparison(old,new)["diagnostic_values_same"])
        self.assertTrue(new["strict"]["exact"])
    def test_A_separate(self):
        x=v.score(self.a,"ok",'{"X":false,"O":false,"Q":false,"U":false}',self.k)
        self.assertTrue(x["strict"]["valid"])
        self.assertTrue(x["strict"]["xo"])
        self.assertFalse(x["strict"]["full"])
        self.assertIsNone(x["strict"]["exact"])
    def test_no_semantic_comparison_for_malformed(self):
        old=self.sc('<think>\n\n</think>\n\n{"value":"3/7"}')
        x=v.comparison(old,self.sc('unparseable'))
        self.assertFalse(x["semantic_comparable"])
        self.assertIsNone(x["diagnostic_values_same"])
    def make_fixture(self,root):
        from pathlib import Path
        import json
        p=v.planmod.load(v.runner.PIN); d=root/p["run_directory"];d.mkdir()
        row=p["rows"][0]
        ident={x:row[x] for x in ("id","mode","dispatch_id","prompt_sha256")}
        http=json.dumps({"choices":[{"finish_reason":"stop","message":{"content":'{"value":"9/23"}'}}]}).encode()
        z={**ident,**v.runner.classify_http(http)}
        m=dict(plan_sha256=v.runner.PIN,runner_sha256=v.sha(Path(v.runner.__file__)),command=[str(root/p["runtime"]["relative_executable"]),"-m",str(root/p["model"]["file"])]+p["args"],runtime_dependency_manifest_sha256=v.runner.RUNTIME_MANIFEST_SHA,runtime_dependency_count=55)
        r=dict(plan_sha256=v.runner.PIN,runner_sha256=m["runner_sha256"],model_sha256=p["model"]["sha256"],runtime_sha256=p["runtime"]["sha256"],server_exited=True,scientific_actual_n=0,human_gold=False,scientific_admission=False,model_training=False,external_source_dispatch=False,dispatched=[row["dispatch_id"]],unobserved=[x["dispatch_id"] for x in p["rows"][1:]],rows=[z],stop_reason="synthetic_fixture_not_real")
        props=dict(model_alias=p["model"]["alias"],template_sha256=p["runtime"]["template_sha256"],context=2048,total_slots=1)
        for name,obj in [("metadata.json",m),("report.json",r),("props_projection.json",props),(row["dispatch_id"]+"-dispatch.json",ident),(row["dispatch_id"]+"-result.json",z)]:
            v.dump(d/name,obj)
        h=d/(row["dispatch_id"]+"-http.json");h.write_bytes(http)
        return d,h
    def test_partial_actual_fixture(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as t,patch.object(v,"ROOT",Path(t)):
            self.make_fixture(Path(t))
            x=v.actual()
            self.assertEqual(x["summaries"]["B_exact"]["strict_valid"],1)
            self.assertEqual(x["summaries"]["B_exact"]["strict_unknown"],3)
            self.assertEqual(x["summaries"]["A_annotation"]["strict_unknown"],4)
            self.assertTrue(x["pairs"][0]["new"]["strict"]["exact"])
            self.assertFalse(x["pairs"][0]["comparison"]["diagnostic_values_same"])
    def test_drifted_http_fixture_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as t,patch.object(v,"ROOT",Path(t)):
            _,h=self.make_fixture(Path(t))
            h.write_bytes(h.read_bytes().replace(b"9/23",b"3/7"))
            with self.assertRaisesRegex(ValueError,"HTTP mismatch"): v.actual()
    def test_drifted_command_fixture_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as t,patch.object(v,"ROOT",Path(t)):
            d,_=self.make_fixture(Path(t))
            p=d/"metadata.json";x=v.load(p);x["command"][-1]="{}";p.write_text(__import__("json").dumps(x))
            with self.assertRaisesRegex(ValueError,"command drift"): v.actual()
    def test_scope_fixture_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as t,patch.object(v,"ROOT",Path(t)):
            d,_=self.make_fixture(Path(t))
            p=d/"report.json";x=v.load(p);x["scientific_actual_n"]=1;p.write_text(__import__("json").dumps(x))
            with self.assertRaisesRegex(ValueError,"scope/server"): v.actual()
if __name__=="__main__": unittest.main()
