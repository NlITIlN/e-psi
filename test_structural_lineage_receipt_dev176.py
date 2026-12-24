import hashlib,json,unittest
from pathlib import Path
from source_screen_dev175 import DFT,EU
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class ActualStructuralLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=R/'evidence/v36_dev176_structural_lineage_actual.json'
        assert sha(p)=='1acd6874903dfed890545229716ce9c1bb5fb7c16741b89f83e23ae42409eb15'
        cls.r=json.loads(p.read_bytes())
    def test_exact_fingerprint_and_source(self):
        r=self.r;self.assertEqual(r['before'],r['after'])
        self.assertEqual(r['before']['tracked']['head'],'a9384a893055657a7b898d87e38dff0ac6917209');self.assertEqual(r['before']['tracked']['tracked_count'],1584)
        self.assertEqual(len(r['before']['external']),37);self.assertEqual(r['runner_sha256'],sha(R/'evidence/v36_dev176_lineage_worker.py.txt'))
        self.assertEqual(r['new_screen_sha256'],sha(R/'source_screen_dev175.py'))
    def test_actual_direct_structural_controls(self):
        z={x['name']:x for x in self.r['results']};self.assertEqual(len(z),6)
        for tag,root in [('dft',DFT),('eurostat',EU)]:
            v=z[tag+'_exact'];self.assertEqual(v['old'],v['new']);self.assertIn(root,v['new']['direct_collisions'])
            v=z[tag+'_structural'];self.assertFalse(v['old']['excluded']);self.assertTrue(v['new']['excluded']);self.assertEqual(v['new']['linked_collisions'],[root])
        for k in ('policy','unrelated'):
            self.assertEqual(z[k]['old'],z[k]['new']);self.assertFalse(z[k]['new']['excluded'])
    def test_output_binding_and_no_admission(self):
        p=R/'evidence/v36_dev176_lineage_stdout.txt'
        self.assertEqual(sha(p),'26739f758b3265932735d2a24c8a4a73831a6d5d7b51fd7bfd07daff689b8f1d')
        d=json.loads(p.read_bytes());self.assertEqual(d['results'],self.r['results']);self.assertEqual(d['seconds'],self.r['seconds'])
        self.assertEqual(len(self.r['stats']),21);self.assertTrue(all(x['computed']==1 for x in self.r['stats'].values()))
        self.assertEqual(sum(x['hits'] for x in self.r['stats'].values()),611)
        for x in self.r['results']:self.assertFalse(x['new']['admitted'] or x['new']['independence_verified'])
    def test_no_grants(self):
        for k in ('scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
