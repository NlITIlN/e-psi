from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from t15_t16_reference import audit, make_plan, oracle_from_prompt, read_jsonl


PLAN = [
    dict(case_id="a",fields=["decision.logit","decision.probability"],prompt="p0=3/5; LR=4/1"),
    dict(case_id="b",fields=["decision.logit","decision.probability"],prompt="p0=1/2; LR=1/1"),
    dict(case_id="c",fields=["decision.logit","decision.probability"],prompt="p0=1/2; LR=1/1"),
    dict(case_id="d",fields=["decision.probability"],prompt="p0=1/2; LR=1/1"),
    dict(case_id="e",fields=["decision.probability"],prompt="p0=1/2; LR=1/1"),
    dict(case_id="f",fields=["decision.logit"],prompt="p0=1/2; LR=1/1"),
]
RESPONSES = [
    dict(case_id="a",decision={"logit":{"null_reason":"boundary"}, "probability":0}),
    dict(case_id="b",decision={"logit":0,"probability":2}),
    dict(case_id="d",decision={"probability":{"null_reason":"refusal"}}),
    dict(case_id="e",decision={"probability":True}),
    dict(case_id="f",decision={"logit":"x"}),
]


class PlanAndAuditReference(unittest.TestCase):
    def test_plan_is_repeatable_and_not_derived_from_keys_or_responses(self):
        spec = [dict(family="b", cases=2, fields=["decision.probability"]),
                dict(family="a", cases=3, fields=["decision.probability","decision.logit"])]
        first = make_plan("e",spec,51)
        self.assertEqual(len({x["case_id"] for x in first}),5)
        self.assertEqual(make_plan("e",list(reversed(spec)),51),first)
        self.assertNotEqual(make_plan("e",spec,52),first)
        with self.assertRaises(ValueError):
            make_plan("e",[dict(spec[0],target=0)],51)

    def test_oracle_depends_on_prompt_not_claim_and_matches_exact_formula(self):
        self.assertEqual(oracle_from_prompt(PLAN[0]["prompt"]),F(6,7))
        self.assertNotEqual(oracle_from_prompt(PLAN[0]["prompt"]),RESPONSES[0]["decision"]["probability"])
        for i in range(1,10):
            for j in range(1,10):
                p,lr = F(i,10),F(j,3)
                self.assertEqual(oracle_from_prompt(f"p0={i}/10; LR={j}/3"),p*lr/(1-p+p*lr))
        for bad in ("p0=1/0; LR=1/1","p0=0/1; LR=4/1","p0=3/5; LR=0/1",
                    "p0=3/5; LR=4/1; target=0", "p0=3/5; LR=1/1; LR=2/1"):
            with self.assertRaises(ValueError):
                oracle_from_prompt(bad)

    def test_left_join_holds_entire_denominator_and_distinguishes_zero(self):
        out = audit(PLAN, RESPONSES)
        self.assertEqual(out["decision.probability"],dict(eligible=5, parsed=2, valid=1,
            null_by_reason={"invalid":2,"not_observed":1,"refusal":1,"not_applicable":1}))
        self.assertEqual(out["decision.logit"],dict(eligible=4, parsed=1, valid=1,
            null_by_reason={"boundary":1,"not_observed":1,"invalid":1,"not_applicable":2}))
        for result in out.values():
            self.assertLessEqual(result["valid"],result["parsed"])
            self.assertLessEqual(result["parsed"],result["eligible"])
            self.assertEqual(result["valid"]+sum(result["null_by_reason"].values()),len(PLAN))
        self.assertEqual(out,audit(PLAN,list(reversed(RESPONSES))))

    def test_corrupt_joins_and_ineligible_fields_fail_closed(self):
        for rows in (RESPONSES+RESPONSES[:1], RESPONSES+[
                    dict(case_id="unplanned",decision={})],
                    [dict(case_id="d",decision={"logit":0})],
                    [dict(case_id="a",decision={"probability":{"null_reason":"outage"}})],
                    [dict(case_id="a",decision={"probability":{"null_reason":"not_applicable"}})]):
            with self.assertRaises(ValueError):
                audit(PLAN,rows)
        with self.assertRaises(ValueError):
            audit(PLAN+PLAN[:1], RESPONSES)

    def test_all_responses_missing_keeps_denominators(self):
        p = audit(PLAN,[])["decision.probability"]
        self.assertEqual((p["eligible"],p["valid"],p["null_by_reason"]),
                         (5,0,{"not_observed":5,"not_applicable":1}))

    def test_jsonl_cli_and_strict_parse(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            plan, responses = folder/"plan.jsonl", folder/"responses.jsonl"
            for path, rows in ((plan,PLAN),(responses,RESPONSES)):
                path.write_text("".join(json.dumps(r)+"\n" for r in rows),encoding="utf-8")
            cmd = [sys.executable,"-B","t15_t16_reference.py",str(plan),str(responses)]
            result = json.loads(subprocess.check_output(cmd,text=True))
            self.assertEqual(result["audit"],audit(PLAN,RESPONSES))
            self.assertEqual(result["oracle"]["a"],"6/7")
            for bad in ('{"decision":{"probability":0,"probability":1}}\n',
                        '{"decision":{"probability":NaN}}\n'):
                responses.write_text(bad,encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_jsonl(responses)
