import unittest
from b_new_structure_replay_dev07 import replay
class NewStructureActualReplay(unittest.TestCase):
    def test_receipt(self):
        d=replay()
        self.assertEqual(d["totals"],dict(planned=36,observed=36,parsed=36,grid_valid=34,logit_eligible=34,oracle_match=5))
        self.assertEqual(d["counts_by_reason"],{"grid_valid":34,"off_grid":2})
        self.assertEqual(sum(len(x["contrasts"]) for x in d["blocks"]),68)
        self.assertEqual(sum(r["exact_contains_target"] for x in d["blocks"] for r in x["contrasts"].values()),15)
    def test_joint_and_drift(self):
        d=replay()
        self.assertTrue(all(not b["control"]["control_logit_gate_pass"] and not b["joint_feasibility"]["prior"]["pair_exact_joint"] and not b["joint_feasibility"]["prior"]["g_compatible"] for b in d["blocks"]))
        self.assertEqual(sum(b["joint_feasibility"]["control"] is not None for b in d["blocks"]),2)
        self.assertEqual(sum(b["joint_feasibility"]["prior"]["b_prior_compatible"] for b in d["blocks"]),2)
        self.assertTrue(all(not b["joint_feasibility"]["control"]["joint_control_relative"] for b in d["blocks"] if b["joint_feasibility"]["control"]))
if __name__=="__main__":unittest.main()
