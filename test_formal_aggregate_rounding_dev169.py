import base64,hashlib,json,re,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev169_formal_aggregate_rounding.json'
PIN='34a59d8eab22a2b9bd78d61baa5733e757b68cf1714d627490e864c69eabd5bb'
def sha(b):return hashlib.sha256(b).hexdigest()
class FormalAggregateRounding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_raw_envelopes(self):
        for x in self.r['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_exact_source(self):
        for n in ('EPsiAggregateRounding.lean','RejectAggregateRounding.lean'):
            b=(D/'formal_real'/n).read_bytes();self.assertEqual(sha(b),self.r['raw_files'][n]['sha256'])
    def test_axioms_and_negative(self):
        read=lambda n:base64.b64decode(self.r['raw_files'][n]['base64']).decode('utf-8')
        out=read('attempt2.stdout');self.assertNotIn('sorryAx',out)
        axioms={n:a.split(', ') for n,a in re.findall(r"'EPsiAggregateRounding\.(\w+)' depends on axioms: \[(.*?)\]",out)}
        self.assertEqual(len(axioms),10);self.assertEqual(axioms,self.r['axioms_by_new_theorem'])
        self.assertTrue(all(set(x)<= {'propext','Classical.choice','Quot.sound'} for x in axioms.values()))
        self.assertIn('Mathlib.Data.Rat.Order does not exist',read('attempt1.stdout'));self.assertIn('False',read('negative.stdout'))
        self.assertEqual([x['exit'] for x in self.r['attempts']],[1,0]);self.assertEqual(self.r['negative_exit'],1)
    def test_no_grants(self):
        for k in ('actual_source_error_proven','actual_rounding_protocol_proven','scientific_admission','source_dispatch','weight_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
