import json,unittest
from pathlib import Path
from lineage_coarsening_dev180 import report,coarsens,closure_reference
D=Path(__file__).resolve().parent
class GraphCoarsening180(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):self.assertEqual(self.r,json.loads((D/'evidence/v36_dev180_graph_coarsening_reference.json').read_bytes()))
    def test_exhaustive_counts(self):
        r=self.r;self.assertEqual(r['graphs'],2**10);self.assertEqual(r['one_edge_additions'],10*2**9)
        self.assertEqual(r['merging_additions']+r['nonmerging_additions'],r['one_edge_additions'])
        self.assertEqual(sum(r['component_count_histogram'].values()),r['graphs'])
        self.assertEqual((r['merging_additions'],r['nonmerging_additions']),(1500,3620))
    def test_merge_split_roster(self):
        fine=closure_reference(tuple('ABC'),[('A','B')]);coarse=closure_reference(tuple('ABC'),[('A','B'),('B','C')])
        self.assertTrue(coarsens(fine,coarse));self.assertFalse(coarsens(coarse,fine))
        with self.assertRaises(ValueError):coarsens(fine,{'A':'A'})
    def test_no_grants(self):
        for k in ('actual_independence_proven','scientific_admission','source_dispatch','model_training','calibration_access','holdout_access'):self.assertIs(self.r[k],False)
if __name__=='__main__':unittest.main()
