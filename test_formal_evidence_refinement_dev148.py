import base64,hashlib,json,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev148_formal_evidence_refinement.json' if (D/'evidence').is_dir() else D/'v36_dev148_formal_evidence_refinement.json'
PIN='55c1e720089d77d64d132571cf684409c5d32c04bcfebbc6bd5455d53e1d97ba'
def sha(b):return hashlib.sha256(b).hexdigest()
class FormalEvidenceRefinement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=P.read_bytes();assert sha(b)==PIN;cls.r=json.loads(b)
    def test_exact_raw_envelopes(self):
        for x in self.r['raw_files'].values():
            b=base64.b64decode(x['base64'],validate=True);self.assertEqual(len(b),x['bytes']);self.assertEqual(sha(b),x['sha256'])
    def test_prior_prefix_and_current_sources(self):
        root=D/'formal_real' if (D/'formal_real').is_dir() else D
        prior=(root/'EPsiSourceSemantics.lean') if (D/'formal_real').is_dir() else D.parent/'e-psi/formal_real/EPsiSourceSemantics.lean'
        self.assertEqual(sha(prior.read_bytes()),self.r['parent_source_sha256'])
        for name in ('EPsiEvidenceRefinement.lean','RejectEvidenceRefinement.lean'):
            b=(root/name).read_bytes();self.assertTrue(b.startswith(prior.read_bytes()));self.assertEqual(sha(b),self.r['raw_files'][name]['sha256'])
    def test_new_axioms_and_negative_attempt(self):
        s=base64.b64decode(self.r['raw_files']['attempt2.stdout']['base64']).decode('utf-8');self.assertNotIn('sorryAx',s)
        self.assertEqual(self.r['new_theorem_count'],11);self.assertEqual(self.r['previous_theorems_rechecked'],16)
        for n in self.r['new_theorems']:
            self.assertIn("'EPsiEvidenceRefinement."+n+"'",s);self.assertTrue(set(self.r['axioms_by_new_theorem'][n])<={'propext','Classical.choice','Quot.sound'})
        self.assertEqual(self.r['final_exit'],0);self.assertEqual(self.r['negative_exit'],1)
        self.assertIn(self.r['negative_goal'],base64.b64decode(self.r['raw_files']['negative.stdout']['base64']).decode('utf-8'))
    def test_no_grants(self):
        for k in ('historical_rubric_changed','scientific_admission','source_dispatch','weight_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
