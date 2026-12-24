import hashlib,json,unittest
from unittest.mock import patch
import successor_supplement_replay_dev209 as m
class Dev209(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.BASE/"evidence/v37_dev209_actual_cli_receipt.json"
        cls.receipt=json.loads(p.read_bytes())
        assert hashlib.sha256(p.read_bytes()).hexdigest()=="5067280bbd296d11eadc1c264948f0d35b4e52d9eda7376142c621dfbba40879"
        assert hashlib.sha256((m.BASE/"successor_supplement_replay_dev209.py").read_bytes()).hexdigest()==cls.receipt["entrypoint_sha256"]
        cls.out=m.run()
    def test_exact_cli_receipt_replay(self):
        self.assertEqual(self.receipt["exit"],0);self.assertEqual(self.receipt["result"],self.out)
    def test_legacy_and_appended_stage_separate(self):
        self.assertEqual([x["stage"] for x in self.out["stages"]],["ac","b","supplement","source_denominator","eligibility","intake","readiness","static_R09"])
        self.assertTrue(all(x["kind"]=="legacy_seven_stage_replay" for x in self.out["stages"][:7]))
        self.assertEqual(self.out["stages"][-1]["kind"],"synthetic_plan_adapter")
        self.assertEqual(self.out["legacy_canonical_sha256"],"850c1b6bf7ea30af476edf89f6e07aa2a38e0be4748ecfac0d2d07e17f81b962")
        self.assertEqual(self.out["reference_checks"]["exact_matrix_cases"],181)
    def test_no_claim_inflation(self):
        for k in ("historical_runner_complete","successor_adopted","scientific_acceptance","model_training","calibration_access","holdout_access"):
            self.assertIs(self.out[k],False)
        self.assertEqual(len(self.out["historical_unmapped_ids"]),12)
        for k in ("historical_ids_closed","scientific_actual_n","new_model_calls"):self.assertEqual(self.out[k],0)
    def test_bad_pin_blocks_before_stage(self):
        pins=dict(m.PINS);pins["evidence/v37_dev207_static_adapter.json"]="0"*64
        with patch.object(m,"PINS",pins),patch.object(m.importlib,"import_module") as stage:
            with self.assertRaisesRegex(ValueError,"supplement pin mismatch"):m.run()
            stage.assert_not_called()
    def test_changed_logical_result_rejects(self):
        with self.assertRaisesRegex(ValueError,"replay differs"):m.match({"complete":True},{"complete":False},"fixture")
if __name__=="__main__":unittest.main()
