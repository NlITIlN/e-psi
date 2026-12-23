import copy,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import a018_nces_local_receipt as r
from a018_nces_local_plan import make
class ReceiptTests(unittest.TestCase):
    def empty(self,p):
        return dict(plan_sha256=r.PLAN_PIN,prior_screen_sha256=r.sha(p.read_bytes()),planned=12,observed=0,qualified_transport=0,missing=12,runs=[],scientific_acceptance=False,model_training=False,human_gold=False,external_reviewed=False)
    def test_actual_frozen_input_pins(self):
        p,k,m=r.load()
        self.assertEqual(len(p),12)
        self.assertEqual(m["plan_sha256"],r.PLAN_PIN)
        self.assertEqual(r.sha((r.BASE/'run_a018_nces_windows.py').read_bytes()),r.RUNNER_PIN)
        self.assertEqual(len(r.RUNNER_PIN),64)
    @unittest.skipUnless(r.PRIOR.exists(),'actual prior screen pending')
    def test_prior_pin(self):
        p,m,_=r.inputs()
        self.assertEqual(m['plan_sha256'],r.PLAN_PIN)
    def test_missing_all_not_imputed(self):
        with tempfile.TemporaryDirectory() as work:
            prior=Path(work)/'prior.json';prior.write_bytes(b'{}')
            d=self.empty(prior)
            with patch.object(r,'PRIOR',prior),patch.object(r,'inputs',return_value=(make(),{},{})):
                self.assertEqual(r.replay(d),d)
    def test_bad_scope(self):
        with tempfile.TemporaryDirectory() as work:
            prior=Path(work)/'prior.json';prior.write_bytes(b'{}');d=self.empty(prior);d['external_reviewed']=True
            with patch.object(r,'PRIOR',prior),patch.object(r,'inputs',return_value=(make(),{},{})):
                with self.assertRaises(ValueError):r.replay(d)
    def test_bad_counts(self):
        with tempfile.TemporaryDirectory() as work:
            prior=Path(work)/'prior.json';prior.write_bytes(b'{}');d=self.empty(prior);d['qualified_transport']=1
            with patch.object(r,'PRIOR',prior),patch.object(r,'inputs',return_value=(make(),{},{})):
                with self.assertRaises(ValueError):r.replay(d)
    @unittest.skipUnless(r.RECEIPT.exists(),'A018 actual local receipt not yet collected')
    def test_actual(self):
        d=r.read(r.RECEIPT);self.assertEqual(r.replay(d),d)
        self.assertEqual(d['observed']+d['missing'],12)
if __name__=='__main__':unittest.main()
