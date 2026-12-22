import copy,unittest
from fractions import Fraction as F
from b_runner_dev01 import *
class RunnerContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=plan(20261223,"b-replay-dev01");cls.keys=oracle_rows(cls.rows);cls.m=manifest(cls.rows,cls.keys)
        cls.obs,cls.sources,cls.mapping=replay(cls.rows)
    def score(self,obs=None):
        return grade(self.rows,self.keys,self.m,self.obs if obs is None else obs)
    def test_receipt_counts_and_raw(self):
        r=self.score();self.assertEqual(r["counts"],dict(eligible=126,parsed=126,valid=115,correct=22,logit_usable=115))
        self.assertEqual(r["null_by_reason"],{"off_grid":11});self.assertEqual(len(self.mapping),126)
        self.assertFalse(r["scientific_acceptance"])
    def test_no_key_in_public_projection(self):
        for p in projection(self.rows):self.assertEqual(set(p),{"case_id","payload"});self.assertEqual(set(p["payload"]),{"model","messages","temperature","seed","max_tokens","stream","cache_prompt"})
    def test_masking_gate(self):
        b=next(x for x in self.score()["blocks"] if (x["model"],x["block"])==("8b","code_chime_v1"))
        self.assertEqual((b["n_compat"],b["m_C"],b["control_all_compatible"]),(0,3,False))
        self.assertEqual(b["control_spread"],"13/20");self.assertEqual(b["max_abs_error"],"7/20")
        self.assertAlmostEqual(b["max_abs_logit_dC"],1.7346010553881064)
        self.assertIsNotNone(b["gT_residual"]);self.assertEqual(b["control_relative_interpretation"],"control_unstable")
    def test_pass_control_not_evidence(self):
        r=self.score();b=next(x for x in r["blocks"] if (x["model"],x["block"])==("1.7b","code_chime_v1"))
        self.assertTrue(b["control_all_compatible"]);self.assertFalse(b["gT_residual"]["within_rounding_band"])
        self.assertFalse(b["rC_scientific_eligible"])
    def test_missing_is_not_zero(self):
        x=self.obs[:-1];r=self.score(x);self.assertEqual(r["counts"]["eligible"],126);self.assertEqual(r["null_by_reason"]["not_observed"],1)
        self.assertIsNone(next(i for i in r["ledger"] if i["case_id"]==self.obs[-1]["case_id"])["value"])
    def test_duplicate_unplanned(self):
        for bad in (self.obs+[self.obs[0]], self.obs+[dict(self.obs[0],case_id="unplanned")]):
            with self.assertRaises(ValueError):self.score(bad)
    def test_boundary_format_technical_refusal(self):
        for status,text,detail,reason in [("ok","Probability: 0.00",None,"boundary"),("ok","Probability: .50",None,"invalid_format"),("technical_error","Probability: 0.50","non_stop","technical_error"),("refusal","", "explicit_refusal","refusal")]:
            x=copy.deepcopy(self.obs);x[0].update(status=status,text=text,reason=detail);s=self.score(x)
            self.assertGreaterEqual(s["logit_null_by_reason"][reason],1)
            if reason=="boundary":self.assertTrue(next(i for i in s["ledger"] if i["case_id"]==x[0]["case_id"])["valid"])
    def test_strict_parser(self):
        for bad in ("<think>x</think> Probability: 0.50","Probability: 0.5","Probability: 0.50 and more","Probability: 1.01","Probability: NaN","Probability: 0.50\nProbability: 0.50"):
            self.assertIsNone(decode(bad))
        self.assertEqual(decode("<think>\n\n</think>\nProbability: 0.50"),F(1,2))
    def test_tamper_plan_and_oracle(self):
        rows=copy.deepcopy(self.rows);rows[0]["payload"]["seed"]=43
        with self.assertRaises(ValueError):grade(rows,self.keys,self.m,self.obs)
        with self.assertRaises(ValueError):grade(rows,self.keys,manifest(rows,self.keys),self.obs)
        k=copy.deepcopy(self.keys);k[0]["exact"]="1"
        with self.assertRaises(ValueError):grade(self.rows,k,manifest(self.rows,k),self.obs)
    def test_all_oracles_produce_pass(self):
        expected={k["case_id"]:F(k["grid"]) for k in self.keys}
        ideal=[dict(case_id=r["case_id"],status="ok",text=f"Probability: {float(expected[r['case_id']]):.2f}",reason=None) for r in self.rows]
        s=self.score(ideal);self.assertEqual(s["counts"]["correct"],126)
        self.assertTrue(all(b["control_all_compatible"] and b["gT_residual"]["within_rounding_band"] for b in s["blocks"]))
    def test_gT_survives_invalid_control(self):
        b=next(x for x in self.rows if x["block"]=="code_chime_v1" and x["model"]=="8b" and x["arm"]=="C1")
        s=self.score([x for x in self.obs if x["case_id"]!=b["case_id"]]);q=next(x for x in s["blocks"] if (x["model"],x["block"])==("8b","code_chime_v1"))
        self.assertIsNotNone(q["gT_residual"]);self.assertIsNone(q["rC_descriptive"]);self.assertFalse(q["control_all_compatible"])
    def test_raw_cache_and_stop(self):
        r=self.rows[0];raw={"model":r["payload"]["model"],"choices":[{"finish_reason":"stop","message":{"role":"assistant","content":"Probability: 0.50"}}],"usage":{"prompt_tokens_details":{"cached_tokens":0}},"timings":{"cache_n":0}}
        self.assertEqual(from_http(r,canonical(raw))["status"],"ok")
        raw["timings"]["cache_n"]=1;self.assertEqual(from_http(r,canonical(raw))["reason"],"cache_or_missing_telemetry")
        raw["timings"]["cache_n"]=0;raw["choices"][0]["finish_reason"]="length";self.assertEqual(from_http(r,canonical(raw))["reason"],"non_stop")


    def test_physical_ledger_and_manifest(self):
        path=BASE/"evidence/v36_b_runner_replay_dev01_2026-12-23.json"
        data=strict_json(path.read_bytes())
        self.assertTrue(data["replay_not_preregistered"]);self.assertEqual(data["new_model_calls"],0)
        for name,expected in (("plan",self.rows),("oracle",self.keys),("requests",projection(self.rows))):
            a=data["physical_artifacts"][name];b=(BASE/"evidence"/a["path"]).read_bytes()
            self.assertEqual(sha(b),a["sha256"]);self.assertEqual([strict_json(line) for line in b.splitlines()],expected)
        self.assertEqual(data["score"],self.score())
    def test_r0_independent_of_control(self):
        r=self.score();row=next(x for x in r["blocks"] if (x["model"],x["block"])==("8b","disk_asymmetric"))
        self.assertAlmostEqual(row["r0_descriptive"]["F+"]["point"],0.)
        self.assertAlmostEqual(row["rC_descriptive"]["F+"]["point"],-1.3291359472799413)
        self.assertFalse(row["control_all_compatible"])
        self.assertIsNotNone(row["bT_prior_residual"]);self.assertIsNotNone(row["bT_control_residual"])
