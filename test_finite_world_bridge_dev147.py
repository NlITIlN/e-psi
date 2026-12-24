import json,unittest
from pathlib import Path
from finite_world_bridge_dev147 import classify,exhaustive
D=Path(__file__).resolve().parent
P=D/'evidence/v36_dev147_finite_world_bridge.json' if (D/'evidence').is_dir() else D/'v36_dev147_finite_world_bridge.json'
class FiniteWorldBridge(unittest.TestCase):
    def test_exact_exhaustive(self):
        result=exhaustive();self.assertEqual(result,json.loads(P.read_text(encoding='utf-8')))
        self.assertEqual(result['complete_status_counts'],dict(inconsistent=64,supported=665,contradicted=665,unsupported=2702))
    def test_incomplete_is_not_inconsistent_or_supported(self):
        u=('a','b');self.assertEqual(classify(u,[('a',True,True)]),'incomplete')
        self.assertEqual(classify(u,[('a',False,True)]),'incomplete')
        self.assertEqual(classify(u,[('a',False,True),('b',False,False)]),'inconsistent')
        self.assertEqual(classify(u,[('a',True,True),('b',False,False)]),'supported')
    def test_reject_bad_bindings_and_truth_values(self):
        for u,r in [(('a','a'),[]),(('a',),[('b',True,True)]),(('a',),[('a',1,True)]),(('a',),[('a',True,0)]),(('a',),[('a',True,True),('a',False,False)])]:
            with self.subTest(u=u,r=r),self.assertRaises(ValueError):classify(u,r)
    def test_report_and_latent_not_identical(self):
        u=('latent205','latent208');self.assertEqual(classify(u,[('latent205',True,True),('latent208',True,True)]),'supported')
        self.assertEqual(classify(u,[('latent205',True,False),('latent208',True,True)]),'unsupported')
        self.assertEqual(classify(u,[('latent205',False,False),('latent208',False,True)]),'inconsistent')
    def test_empty_universe_and_boundary(self):
        self.assertEqual(classify([],[]),'inconsistent');self.assertEqual(exhaustive(0)['complete_cases'],1)
        with self.assertRaises(ValueError):exhaustive(9)
if __name__=='__main__':unittest.main()
