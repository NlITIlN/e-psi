import base64,hashlib,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev144_formal_snapshot_scope.json' if (D/'evidence').is_dir() else D/'v36_dev144_formal_snapshot_scope.json'
PIN='f5fc8934c4fb70ae5a3685aba19067d28bad503bf12501e98e5d045a743e2ee2'
def sha(b):return hashlib.sha256(b).hexdigest()
class TestFormalSnapshotScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.d=json.loads(b)
    def test_raw_envelopes(self):
        for x in self.d['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True)
            self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_final_source_and_axiom_log(self):
        r=self.d['raw_files'];p=(D/'formal_real/EPsiSnapshotScope.lean') if (D/'formal_real').is_dir() else (D/'EPsiSnapshotScope.lean')
        self.assertEqual(sha(p.read_bytes()),self.d['source_sha256'])
        nr=(D/'formal_real/RejectSnapshotScope.lean') if (D/'formal_real').is_dir() else (D/'RejectSnapshotScope.lean')
        self.assertEqual(sha(nr.read_bytes()),r['RejectSnapshotScope.lean']['sha256'])
        log=base64.b64decode(r['proof-attempt3.stdout']['base64']).decode('utf-8')
        for n in self.d['named_theorems']:
            self.assertIn("'EPsiSnapshotScope."+n+"' depends on axioms: [propext, Classical.choice, Quot.sound]",log)
        self.assertEqual(self.d['theorem_count'],8)
        self.assertNotIn('sorryAx',log)
    def test_failed_attempts_and_negative_preserved(self):
        r=self.d['raw_files'];self.assertEqual(self.d['attempt_exits'],[1,1,0])
        self.assertEqual(self.d['final_exit'],0)
        self.assertEqual(self.d['negative_exit'],1)
        self.assertIn('False',base64.b64decode(r['negative.stdout']['base64']).decode('utf-8'))
    def test_no_grants(self):
        for k in ('scientific_admission','independence_verified','human_reference','model_training','calibration_access','holdout_access'):self.assertIs(self.d[k],False)
        self.assertFalse(self.d['sorryAx'])
if __name__=='__main__':unittest.main()
