import base64,collections,hashlib,itertools,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v37_dev197_formal_finite_draw_counts.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def rank_count(Q,M,b):return 0 if b==0 else Q**(b-1)+(Q-M)*rank_count(Q,M,b-1)
class Dev197(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=P.read_bytes();assert sha(data)=='6bb6cf7f5eda7b9ebd376f853b6f05951a536c013670d5aeeb0a78b999513c7f';cls.r=json.loads(data)
    def test_exact_sources_and_logs(self):
        for rec in self.r['source_manifest']:
            b=(D/rec['path']).read_bytes();self.assertEqual((len(b),sha(b)),(rec['bytes'],rec['sha256']))
        for rec in self.r['raw_files'].values():
            b=base64.b64decode(rec['base64'],validate=True);self.assertEqual((len(b),sha(b)),(rec['bytes'],rec['sha256']))
        self.assertEqual(len(self.r['theorems']),5);self.assertEqual(set(self.r['theorems'].values()),{'propext'})
    def test_exhaustive_transcripts(self):
        checked=0
        for Q in range(1,7):
            for M in range(1,Q+1):
                for b in range(0,5):
                    c=collections.Counter(next((x for x in seq if x<M),None) for seq in itertools.product(range(Q),repeat=b));self.assertEqual(c[None],(Q-M)**b);self.assertEqual([c[i] for i in range(M)],[rank_count(Q,M,b)]*M);self.assertEqual(M*rank_count(Q,M,b)+(Q-M)**b,Q**b);checked+=1
        self.assertEqual(checked,105)
    def test_negative_control(self):
        self.assertEqual(self.r['positive_exit'],0);self.assertEqual(self.r['negative_exit'],1);self.assertIn('unsolved goals',base64.b64decode(self.r['raw_files']['dev197-lean-negative.stdout']['base64']).decode())
    def test_no_probability_assumption_inference(self):
        for key in ('scientific_admission','actual_source_use','randomness_verified','model_training','calibration_access','holdout_access'):self.assertIs(self.r[key],False)
if __name__=='__main__':unittest.main()
