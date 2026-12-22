import unittest
from b_joint_grid_sensitivity_dev05 import exhaustive,diagnostic_gates
class GridSensitivityTests(unittest.TestCase):
    def test_complete_grid(self):
        results=exhaustive()
        for root, d in results.items():
            self.assertEqual(d["edge"]["pairs"],72)
            self.assertEqual(d["other"]["pairs"],289)
            self.assertEqual(sum(r["joint"] for r in d.values()),1)
            for r in d.values():
                self.assertEqual(r["g_compatible"],r["g_compatible_but_T_wrong"]+r["joint"])
                self.assertEqual(r["both_marginal"],r["both_marginal_but_joint_false"]+r["joint"])
    def test_verified_aggregates(self):
        d=exhaustive()
        self.assertEqual(d["latent"]["edge"]["g_compatible_but_T_wrong"],12)
        self.assertEqual(d["union"]["edge"]["g_compatible_but_T_wrong"],10)
        self.assertEqual(d["latent"]["other"]["both_marginal_but_joint_false"],1)
        self.assertEqual(d["union"]["other"]["both_marginal_but_joint_false"],2)
    def test_separate_neutral_and_control(self):
        _,g=diagnostic_gates()
        self.assertEqual(sum(r["control_prob"] is True for r in g),2)
        self.assertEqual(sum(r["genuine_T_pair"] is True for r in g),0)
        self.assertEqual(sum(r["neutral_FW"] is True for r in g),1)
if __name__=="__main__":unittest.main()
