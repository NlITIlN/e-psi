import base64,hashlib,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev146_formal_source_semantics.json' if (D/'evidence').is_dir() else D/'v36_dev146_formal_source_semantics.json'
PIN='505909711d0f1b72fd11cfb5319dc28e9c7722f728b7e6e9b6ffde4ae881da37'
def sha(b):return hashlib.sha256(b).hexdigest()
class TestFormalSourceSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.d=json.loads(b)
    def test_raw_envelopes(self):
        for x in self.d['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True)
            self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_final_source_and_axiom_log(self):
        r=self.d['raw_files'];p=(D/'formal_real/EPsiSourceSemantics.lean') if (D/'formal_real').is_dir() else (D/'EPsiSourceSemantics.lean')
        self.assertEqual(sha(p.read_bytes()),self.d['source_sha256'])
        nr=(D/'formal_real/RejectSourceSemantics.lean') if (D/'formal_real').is_dir() else (D/'RejectSourceSemantics.lean')
        self.assertEqual(sha(nr.read_bytes()),r['RejectSourceSemantics.lean']['sha256'])
        log=base64.b64decode(r['attempt1.stdout']['base64']).decode('utf-8')
        for n in self.d['named_theorems']:
            self.assertIn("'EPsiSourceSemantics."+n+"'",log)
            self.assertTrue(set(self.d['axioms_by_theorem'][n])<={'propext','Classical.choice','Quot.sound'})
        self.assertEqual(self.d['theorem_count'],16)
        self.assertNotIn('sorryAx',log)
    def test_negative_and_no_grants(self):
        r=self.d['raw_files'];self.assertEqual(self.d['final_exit'],0)
        self.assertEqual(self.d['negative_exit'],1)
        self.assertIn('none = some EPsiSourceSemantics.Label.supported',base64.b64decode(r['negative.stdout']['base64']).decode('utf-8'))
        for k in ('scientific_admission','independence_verified','human_reference','model_training','calibration_access','holdout_access'):self.assertIs(self.d[k],False)
        self.assertFalse(self.d['sorryAx'])
if __name__=='__main__':unittest.main()
