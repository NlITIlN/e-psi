import hashlib,json,unittest
from unittest.mock import patch
import successor_supplement_replay_dev213 as m
class Dev213(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.BASE/"evidence/v37_dev213_actual_cli_receipt.json"
        assert hashlib.sha256(p.read_bytes()).hexdigest()=="111e37a6d13d3d601d3b01ce6ff62c971a39c1c0502f3538b715e48cbcc3d7b0"
        cls.receipt=json.loads(p.read_bytes());assert m.digest((m.BASE/"successor_supplement_replay_dev213.py").read_bytes())==cls.receipt["entrypoint_sha256"]
        cls.out=m.run()
    def test_receipt(self):
        self.assertEqual(self.receipt["exit"],0);self.assertTrue(self.receipt["stderr_empty"]);self.assertEqual(self.out,self.receipt["result"])
    def test_preserved_predecessor_and_named_stage(self):
        old=m.read("evidence/v37_dev209_actual_cli_receipt.json")["result"]
        self.assertEqual(self.out["stages"][:8],old["stages"])
        self.assertEqual(self.out["predecessor_canonical_sha256"],"2db5927fa0989a06d4f9635985bf6e1b4a45cba4b4a57aef5774e71b361fd686")
        self.assertEqual(self.out["legacy_canonical_sha256"],"850c1b6bf7ea30af476edf89f6e07aa2a38e0be4748ecfac0d2d07e17f81b962")
        self.assertEqual(self.out["stages"][-1]["stage"],"dynamics_panel_R11")
        self.assertEqual(self.out["stages"][-1]["canonical_sha256"],"28e188ff4ac4bd3c6f727783793a347b4776b68d10f78f9d7523fcf9e20a8544")
        self.assertEqual(len(self.out["stages"]),9)
    def test_r11_actual_results(self):
        self.assertEqual(self.out["r11_reference"]["fixtures"],1820)
        self.assertEqual(self.out["r11_reference"]["labeled_completions"],9796)
        self.assertEqual(self.out["r11_panel_joint_coverage"],{"independent":"361/400","correlated":"19/20","without_evidence":None})
    def test_no_scope_inflation(self):
        for k in ("historical_runner_complete","successor_adopted","scientific_acceptance","model_training","calibration_access","holdout_access"):self.assertIs(self.out[k],False)
        for k in ("historical_ids_closed","scientific_actual_n","new_model_calls"):self.assertEqual(self.out[k],0)
        self.assertEqual(len(self.out["historical_unmapped_ids"]),12)
    def test_bad_pin_blocks_predecessor(self):
        pins=dict(m.PINS);pins["evidence/v37_dev212_panel_guard.json"]="0"*64
        with patch.object(m,"PINS",pins),patch.object(m.importlib,"import_module") as stage:
            with self.assertRaisesRegex(ValueError,"Dev213 pin mismatch"):m.run()
            stage.assert_not_called()
if __name__=="__main__":unittest.main()
