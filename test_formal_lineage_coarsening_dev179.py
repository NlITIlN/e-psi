import base64,hashlib,json,re,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev179_formal_lineage_coarsening.json'
PIN='89ac0d620641fd6eec9b39ce2254ede45b1d6b2dc00640bc30574eef150374eb'
def sha(b):return hashlib.sha256(b).hexdigest()
class FormalLineageCoarsening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_raw_envelopes(self):
        for x in self.r['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_exact_source(self):
        for n in ('EPsiLineageCoarsening.lean','RejectLineageCoarsening.lean'):
            b=(D/'formal_real'/n).read_bytes();self.assertEqual(sha(b),self.r['raw_files'][n]['sha256'])
    def test_axioms_and_negative(self):
        read=lambda n:base64.b64decode(self.r['raw_files'][n]['base64']).decode('utf-8')
        out=read('positive.stdout');self.assertNotIn('sorryAx',out)
        axioms={n:a.split(', ') if a else [] for n,a in re.findall(r"'EPsiLineageCoarsening\.(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)",out)}
        self.assertEqual(len(axioms),6);self.assertEqual(axioms,self.r['axioms_by_new_theorem'])
        self.assertTrue(all(set(x)<= {'propext','Classical.choice','Quot.sound'} for x in axioms.values()))
        self.assertIn('is false',read('negative.stdout'));self.assertEqual(self.r['final_exit'],0);self.assertEqual(self.r['negative_exit'],1)
    def test_no_grants(self):
        for k in ('actual_independence_proven','scientific_admission','source_dispatch','weight_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
