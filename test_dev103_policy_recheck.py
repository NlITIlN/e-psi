from unittest import TestCase
from pathlib import Path
import json,hashlib
BASE=Path(__file__).parent
class RestrictedPolicyDev103(TestCase):
    def setUp(self):
        raw=(BASE/"evidence/v36_dev103_policy_recheck.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"533d933ded97f29dc1418014120a0e753c57b073227614d0e4b8dc40498ee8a5")
        self.d=json.loads(raw)
    def test_exact_restricted_roster_and_policy_urls(self):
        original=json.loads((BASE/self.d["prior_receipt"]).read_bytes())
        statuses={"noncommercial_or_specific_permission_review","upstream_rights_review","explicit_ai_training_restriction"}
        existing={r["root"]:r["rights_evidence_url"] for r in original["roots"] if r["rights_status"] in statuses}
        actual={r["root"]:r["policy"] for r in self.d["rows"]}
        self.assertEqual(len(actual),6);self.assertEqual(actual,existing)
    def test_no_clearance_or_source_dispatch(self):
        self.assertEqual(self.d["new_scientific_admissions"],0)
        for k in ("new_legal_clearance","new_source_content_retained","restricted_source_dispatch","external_rights_holder_contact","model_training"):self.assertFalse(self.d[k])
        self.assertTrue(self.d["exclude_future_calibration_holdout"])
        self.assertTrue(self.d["existing_historical_receipts_unchanged"])
        self.assertTrue(all(x["project_disposition"]=="keep_excluded_pending_specific_rights_determination" and x["missing"] for x in self.d["rows"]))
    def test_unesco_scope_distinction(self):
        x=next(r for r in self.d["rows"] if r["root"]=="unesco_45com_inscriptions_2023")
        self.assertIn("text/data mining",x["observed"])
        self.assertIn("no weight update",x["missing"])
