import unittest
from fractions import Fraction as F
from trajectory_dev21 import build,PATH,distribution,deltas,dp,convergence,half_l1
from b_runner_dev01 import sha,strict_json
class TrajectoryDev21(unittest.TestCase):
    def test_receipt(self):
        b=PATH.read_bytes();self.assertEqual(sha(b),'b64ce25b8033dd32094595a6686eb0399a898941ef53a09651e6393c33194506');d=build();self.assertEqual(strict_json(b),d);self.assertEqual(d['exhaustive'],{'trajectories':1554,'delta_paths':11110})
    def test_path_and_net_are_different(self):
        z={(F(0),F(0))};p={(F(1),F(-1))};n={(F(-1),F(1))};self.assertEqual(dp([p,n]),{((F(-2),F(2)),F(2))});self.assertEqual(dp([z,z|p|n,z]),{((F(0),F(0)),F(0)),((F(0),F(0)),F(1))});self.assertEqual(dp([z]),{((F(0),F(0)),None)})
    def test_dropout_can_explain_observed_shift(self):
        self.assertEqual(distribution((1,0),1),{(F(1),F(0)),(F(1,2),F(1,2))})
        z=deltas(((1,1),0),((1,1),0));d=deltas(((1,0),1),((1,1),0));self.assertEqual(dp([z,d]),{((F(0),F(0)),F(0)),((F(1,2),F(-1,2)),F(1,2))})
    def test_convergence_boundary(self):
        self.assertIsNone(convergence(F(0),F(0)));self.assertIsNone(convergence(F(0),F(1,2)));self.assertEqual(convergence(F(1,4),F(1)),F(-3));self.assertEqual(convergence(F(1,4),F(0)),F(1))
        with self.assertRaises(ValueError):convergence(F(-1),F(0))
