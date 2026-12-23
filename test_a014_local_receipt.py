import unittest
from a014_local_receipt import transport_validate,build_blind,validate_blind,RULES,MODELSHA,PLAN_PIN
from a014_local_plan import load,path
from a010_local_plan import path as old_path
from b_runner_dev01 import strict_json
class A014TransportFixtures(unittest.TestCase):
    def fixture(self):
        p,_,_=load();old=strict_json(old_path("transport_receipt").read_bytes())["metadata"]
        rows=[dict(model=r["model"],label=r["label"],dispatch_id=r["dispatch_id"],observation=None,qualified=False,wire_kind=None,http_sha256=None,http_b64=None) for r in p]
        return dict(plan_sha256=PLAN_PIN,planned=12,observed=0,qualified_transport=0,metadata=old,rows=rows,scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)
    def test_missing_preserves_planned_denominator(self):
        d=transport_validate(self.fixture());b=validate_blind(d,build_blind(d))
        self.assertEqual((b["planned_cases"],b["qualified_cases"],b["planned_votes"],b["slots_per_provider_dispatched"]),(12,0,108,0))
        self.assertTrue(all(not p["rows"] for p in b["providers"].values()))
    def test_wrong_qualification_rejected(self):
        d=self.fixture();d["rows"][0]["qualified"]=True
        with self.assertRaises(ValueError):transport_validate(d)
        d=self.fixture();d["metadata"]["1.7b"]["model_sha256"]="different"
        with self.assertRaises(ValueError):transport_validate(d)
    def test_new_rubric_is_explicit(self):
        for phrase in ("standalone sufficient","purported answer","genuinely different measure","ambiguous tolerance","outer JSON array"):
            self.assertIn(phrase,RULES)

    def test_pinned_actual_transport_and_blind(self):
        from b_runner_dev01 import sha
        raw=path("transport_receipt").read_bytes();blind=path("blind_plan").read_bytes()
        self.assertEqual(sha(raw),"4960eb241da623dcba602e572fa894a95418340a0586ac6b10fd39168e68d696")
        self.assertEqual(sha(blind),"cfbb4c92c5480ea3ad894655aa4945a18826ade2ce3be4c4ee3bc1f8e3f9e151")
        d=transport_validate(strict_json(raw));b=validate_blind(d,strict_json(blind))
        self.assertEqual((d["observed"],d["qualified_transport"],b["slots_per_provider_dispatched"],b["planned_votes"]),(12,12,36,108))
