import base64,hashlib,json,re,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev183_formal_macro_ba_optimizer.json'
PIN='4fbd24b5e55be4aec9e961496076d80b59f2374d6f127db2161c6e4b171c800e'
def sha(b):return hashlib.sha256(b).hexdigest()
class FormalMacroBAOptimizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_raw_envelopes(self):
        for x in self.r['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_exact_source(self):
        for n in ('EPsiMacroBAOptimizer.lean','RejectMacroBAOptimizer.lean'):
            b=(D/'formal_real'/n).read_bytes();self.assertEqual(sha(b),self.r['raw_files'][n]['sha256'])
            if n=='EPsiMacroBAOptimizer.lean':self.assertNotRegex(b.decode(),r'\b(sorry|admit|axiom)\b')
    def test_failed_attempt_not_final_proof(self):
        read=lambda n:base64.b64decode(self.r['raw_files'][n]['base64']).decode('utf-8')
        out=read('attempt2.stdout');self.assertNotIn('sorryAx',out)
        axioms={n:a.split(', ') for n,a in re.findall(r"'EPsiMacroBAOptimizer\.(\w+)' depends on axioms: \[(.*?)\]",out)}
        self.assertEqual(len(axioms),4);self.assertEqual(axioms,self.r['axioms_by_new_theorem'])
        self.assertTrue(all(set(x)<= {'propext','Classical.choice','Quot.sound'} for x in axioms.values()))
        self.assertIn('Unknown identifier `sum_div`',read('attempt1.stdout'));self.assertIn('sorryAx',read('attempt1.stdout'))
        self.assertIn('False',read('negative.stdout'));self.assertEqual([x['exit'] for x in self.r['attempts']],[1,0]);self.assertEqual(self.r['negative_exit'],1)
    def test_no_grants(self):
        for k in ('actual_independence_proven','scientific_admission','source_dispatch','weight_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
