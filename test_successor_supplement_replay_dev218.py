import hashlib,json,unittest
from unittest.mock import patch
import successor_supplement_replay_dev218 as m
class Dev218(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=m.BASE/"evidence/v37_dev218_actual_cli_receipt.json"
        assert hashlib.sha256(p.read_bytes()).hexdigest()=="1d3cc2bc42b3cd93470b03e98e616e1aa872c2bea8c36477c49f9bc1bc6d0047"
        cls.receipt=json.loads(p.read_bytes());assert m.digest((m.BASE/"successor_supplement_replay_dev218.py").read_bytes())==cls.receipt["entrypoint_sha256"]
        cls.out=m.run()
    def test_receipt(self):
        self.assertEqual(self.receipt["exit"],0);self.assertTrue(self.receipt["stderr_empty"]);self.assertEqual(self.out,self.receipt["result"])
    def test_predecessor_unchanged(self):
        old=m.read("evidence/v37_dev213_actual_cli_receipt.json")["result"]
        self.assertEqual(self.out["stages"][:9],old["stages"])
        self.assertEqual(self.out["predecessor_canonical_sha256"],"46c717f85937c7f495274ef3716aad9560b39074e3b270bccc093d00d73da331")
        self.assertEqual(self.out["legacy_canonical_sha256"],"850c1b6bf7ea30af476edf89f6e07aa2a38e0be4748ecfac0d2d07e17f81b962")
        self.assertEqual(len(self.out["stages"]),10);self.assertEqual(self.out["stages"][-1]["stage"],"episode_projection_R12")
        self.assertEqual(self.out["stages"][-1]["canonical_sha256"],"6d245b28bc4578ce5be3e4026345c08a3f734c2376743f4d2444552db7d880d1")
    def test_actual_reference(self):
        self.assertEqual(self.out["r12_reference"]["cases"],5619)
        self.assertEqual(set(self.out["r12_view_manifests"]),{"True","False"})
    def test_scope_and_unmapped(self):
        for k in ("historical_runner_complete","successor_adopted","scientific_acceptance","model_training","calibration_access","holdout_access"):self.assertIs(self.out[k],False)
        for k in ("historical_ids_closed","scientific_actual_n","new_model_calls"):self.assertEqual(self.out[k],0)
        self.assertEqual(len(self.out["historical_unmapped_ids"]),12)
    def test_pin_failure_before_invocation(self):
        pins=dict(m.PINS);pins["evidence/v37_dev216_episode_projection.json"]="0"*64
        with patch.object(m,"PINS",pins),patch.object(m.importlib,"import_module") as stage:
            with self.assertRaisesRegex(ValueError,"Dev218 pin mismatch"):m.run()
            stage.assert_not_called()
if __name__=="__main__":unittest.main()
