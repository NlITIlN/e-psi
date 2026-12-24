import json,unittest
from pathlib import Path
from evidence_refinement_bridge_dev149 import diagnostics
from finite_world_bridge_dev147 import classify
D=Path(__file__).resolve().parent
class RefinementBridge(unittest.TestCase):
    def test_exact_receipt(self):
        r=diagnostics();self.assertEqual(r,json.loads((D/'evidence/v36_dev149_evidence_refinement_bridge.json').read_text(encoding='utf-8')))
        self.assertEqual(r['complete_refinement_pairs'],46656)
    def test_single_world(self):
        r=diagnostics(1);self.assertEqual(r['transition_counts'],{'inconsistent->inconsistent':2,'supported->supported':1,'supported->inconsistent':1,'contradicted->contradicted':1,'contradicted->inconsistent':1})
    def test_changed_proposition_not_refinement(self):
        u=('x',);self.assertEqual(classify(u,[('x',True,True)]),'supported');self.assertEqual(classify(u,[('x',True,False)]),'contradicted')
    def test_old_worlds_reintroduced_not_refinement(self):
        u=('x','y');self.assertEqual(classify(u,[('x',True,True),('y',False,False)]),'supported');self.assertEqual(classify(u,[('x',True,True),('y',True,False)]),'unsupported')
    def test_missing_is_not_elimination(self):
        u=('x','y');self.assertEqual(classify(u,[('x',True,True)]),'incomplete');self.assertEqual(classify(u,[('x',True,True),('y',False,False)]),'supported')
if __name__=='__main__':unittest.main()
