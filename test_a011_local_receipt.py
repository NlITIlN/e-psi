import unittest,copy
from a011_local_receipt import transport_validate,build_blind,validate_blind,RULES,MODELSHA
from a011_local_plan import load
from a010_local_plan import path as old_path
from b_runner_dev01 import strict_json
from a011_seen_prompt_delta import PLAN_PIN

class TransportMissingFixtures(unittest.TestCase):
    def fixture(self):
        p,_,_=load();old=strict_json(old_path("transport_receipt").read_bytes())["metadata"]
        rows=[dict(model=r["model"],label=r["label"],dispatch_id=r["dispatch_id"],observation=None,qualified=False,wire_kind=None,http_sha256=None,http_b64=None) for r in p]
        return dict(plan_sha256=PLAN_PIN,planned=12,observed=0,qualified_transport=0,metadata=old,rows=rows,scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)
    def test_synthetic_missing_preserves_planned_denominator(self):
        d=transport_validate(self.fixture());b=validate_blind(d,build_blind(d))
        self.assertEqual((b["planned_cases"],b["qualified_cases"],b["planned_votes"],b["slots_per_provider_dispatched"]),(12,0,96,0))
        self.assertTrue(all(not p["rows"] for p in b["providers"].values()))
    def test_invented_qualification_and_metadata_rejected(self):
        for field,val in (("qualified",True),("http_sha256","fake"),("wire_kind","http_json"),("qualified",1)):
            d=self.fixture();d["rows"][0][field]=val
            with self.assertRaises(ValueError):transport_validate(d)
        d=self.fixture();d["metadata"]["1.7b"]["model_sha256"]="different"
        with self.assertRaises(ValueError):transport_validate(d)
    def test_quote_rule_separates_presence_from_fidelity(self):
        self.assertIn("standalone sufficient",RULES)
        self.assertIn("merely locates the claim",RULES)
        self.assertIn("even a false claim",RULES)
    def test_pinned_actual_transport_and_blind_projection(self):
        from a011_local_plan import path
        from b_runner_dev01 import sha
        raw=path("transport_receipt").read_bytes(); blind=path("blind_plan").read_bytes()
        self.assertEqual(sha(raw),'025bb82b217416fc65bc979f21a5e7adb6ed9922c138e4f405eaf9a6ce82d70b')
        self.assertEqual(sha(blind),'fd2eb6c76e9a6efe92e41d5f33d4f6bfa05e7785020d7b1cdb782c57d4a18ead')
        d=transport_validate(strict_json(raw)); b=validate_blind(d,strict_json(blind))
        self.assertEqual((d['observed'],d['qualified_transport'],b['slots_per_provider_dispatched']),(12,12,32))
        self.assertEqual(b['planned_votes'],96)
if __name__=='__main__':unittest.main()
